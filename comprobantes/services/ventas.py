from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Iterable

from django.db import transaction
from django.utils import timezone

from core.exceptions import ReglaNegocioError
from cartera.models import Persona, PersonaRol, RolPersonaChoices
from core.models import Usuario
from inventario.models import Producto
from comprobantes.models import (
    EstadoContableChoices,
    TipoComprobanteChoices,
    TipoPagoChoices,
    Venta,
)
from comprobantes.services.contabilidad import ContabilidadService
from inventario.services.inventario import InventarioService
from core.services.money import CERO, cantidad_entera, dinero


@dataclass(frozen=True)
class ItemVenta:
    producto_id: int
    cantidad: int
    precio_unitario: Decimal | str | int
    descuento_unitario: Decimal | str | int = CERO


class VentasService:
    @transaction.atomic
    def registrar_venta(
        self,
        *,
        items: Iterable[ItemVenta],
        usuario: Usuario,
        tipo_pago=TipoPagoChoices.EFECTIVO,
        efectivo_recibido=None,
        cliente_id=None,
        tipo_comprobante=TipoComprobanteChoices.FACTURA,
        fecha_hora: datetime | None = None,
        observaciones=None,
    ):
        items = tuple(items)
        if not items:
            raise ReglaNegocioError("La venta debe incluir al menos un producto.")
        if tipo_pago not in TipoPagoChoices.values:
            raise ReglaNegocioError("El tipo de pago no es válido.")
        if tipo_comprobante not in TipoComprobanteChoices.values:
            raise ReglaNegocioError("El tipo de comprobante no es válido.")

        ids_producto = {item.producto_id for item in items}
        productos = (
            Producto.objects.select_for_update()
            .filter(pk__in=ids_producto)
            .select_related("categoria")
            .order_by("pk")
            .in_bulk()
        )
        if ids_producto - productos.keys():
            raise ReglaNegocioError("Uno o más productos de la venta no existen.")

        subtotal = CERO
        descuento_total = CERO
        items_normalizados = []
        for item in items:
            cantidad = cantidad_entera(item.cantidad)
            precio = dinero(item.precio_unitario, "precio unitario")
            descuento = dinero(item.descuento_unitario, "descuento unitario")
            producto = productos[item.producto_id]
            if not producto.activo:
                raise ReglaNegocioError(f"El producto {producto.nombre} está inactivo.")
            if cantidad <= 0:
                raise ReglaNegocioError("La cantidad de cada producto debe ser mayor que cero.")
            if precio < CERO or descuento < CERO or descuento > precio:
                raise ReglaNegocioError("El precio o descuento de un producto no es válido.")

            subtotal += dinero(cantidad * (precio - descuento))
            descuento_total += dinero(cantidad * descuento)
            items_normalizados.append((producto, cantidad, precio, descuento))

        taxes = ContabilidadService.calcular_impuestos_venta(dinero(subtotal))
        efectivo = (
            None
            if efectivo_recibido is None
            else dinero(efectivo_recibido, "efectivo recibido")
        )
        if tipo_pago == TipoPagoChoices.EFECTIVO:
            if efectivo is None or efectivo < taxes.total:
                raise ReglaNegocioError(
                    f"El efectivo recibido debe cubrir el total de Bs. {taxes.total:.2f}."
                )
        elif efectivo is not None and efectivo < CERO:
            raise ReglaNegocioError("El efectivo recibido no puede ser negativo.")

        cliente = None
        if cliente_id is not None:
            try:
                cliente = Persona.objects.get(pk=cliente_id, activo=True)
            except Persona.DoesNotExist as exc:
                raise ReglaNegocioError("El cliente no existe o está inactivo.") from exc
            if not PersonaRol.objects.filter(
                persona=cliente,
                rol=RolPersonaChoices.CLIENTE,
            ).exists():
                raise ReglaNegocioError("La persona seleccionada no está registrada como cliente.")

        venta = Venta.objects.create(
            fecha_hora=fecha_hora or timezone.now(),
            tipo_comprobante=tipo_comprobante,
            subtotal=dinero(subtotal),
            iva=taxes.iva,
            it=taxes.it,
            descuento=dinero(descuento_total),
            tipo_pago=tipo_pago,
            efectivo_recibido=efectivo,
            observaciones=observaciones,
            estado_contable=EstadoContableChoices.NO_CONTABILIZADO,
            usuario=usuario,
            sucursal=usuario.sucursal,
            cliente=cliente,
        )

        inventario = InventarioService()
        for producto, cantidad, precio, descuento in items_normalizados:
            asignaciones = inventario.consumir_peps(
                producto_id=producto.pk,
                cantidad=cantidad,
                usuario=usuario,
                referencia="venta",
                referencia_id=venta.pk,
                sucursal=venta.sucursal,
            )
            for asignacion in asignaciones:
                venta.detalles.create(
                    producto=producto,
                    lote=asignacion.lote,
                    cantidad=asignacion.cantidad,
                    precio_unitario=precio,
                    costo_unitario=asignacion.costo_unitario,
                    descuento_unitario=descuento,
                )

        ContabilidadService().contabilizar_venta(venta, usuario)
        return Venta.objects.select_related("asiento", "cliente").get(pk=venta.pk)
