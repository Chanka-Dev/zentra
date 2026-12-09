from datetime import date
from typing import Mapping

from django.db import transaction
from django.utils import timezone

from core.exceptions import ReglaNegocioError
from cartera.models import PersonaRol, RolPersonaChoices
from core.models import Usuario
from inventario.models import Producto
from comprobantes.models import (
    Compra,
    DetalleCompra,
    EstadoCompraChoices,
)
from comprobantes.services.contabilidad import ContabilidadService
from inventario.services.inventario import InventarioService
from core.services.money import CERO, cantidad_entera, dinero


class ComprasService:
    @transaction.atomic
    def recibir_compra(
        self,
        *,
        compra_id: int,
        usuario: Usuario,
        fecha_recepcion: date | None = None,
        caducidades: Mapping[int, date] | None = None,
    ):
        compra = (
            Compra.objects.select_for_update()
            .select_related("proveedor", "usuario", "sucursal")
            .get(pk=compra_id)
        )
        if compra.sucursal_id is None and usuario.sucursal_id is not None:
            compra.sucursal = usuario.sucursal
            compra.save(update_fields=("sucursal",))
        if compra.estado != EstadoCompraChoices.PENDIENTE:
            raise ReglaNegocioError("Solo se pueden recibir compras pendientes.")
        es_proveedor_activo = compra.proveedor.activo and PersonaRol.objects.filter(
            persona=compra.proveedor,
            rol=RolPersonaChoices.PROVEEDOR,
        ).exists()
        if not es_proveedor_activo:
            raise ReglaNegocioError("La persona asociada no está activa como proveedor.")

        fecha_recepcion = fecha_recepcion or timezone.localdate()
        if fecha_recepcion < compra.fecha_compra:
            raise ReglaNegocioError("La fecha de recepción no puede preceder a la compra.")

        detalles = list(
            DetalleCompra.objects.select_for_update()
            .filter(compra=compra)
            .select_related("producto")
            .order_by("pk")
        )
        if not detalles:
            raise ReglaNegocioError("No se puede recibir una compra sin detalles.")
        if any(detalle.lote_id is not None for detalle in detalles):
            raise ReglaNegocioError(
                "La compra ya tiene lotes asociados y no puede recibirse otra vez."
            )
        list(
            Producto.objects.select_for_update()
            .filter(pk__in={detalle.producto_id for detalle in detalles})
            .order_by("pk")
            .values_list("pk", flat=True)
        )

        caducidades = caducidades or {}
        ids_detalle = {detalle.pk for detalle in detalles}
        if set(caducidades) - ids_detalle:
            raise ReglaNegocioError(
                "Se indicó una caducidad para un detalle que no pertenece a la compra."
            )

        subtotal_calculado = CERO
        inventario = InventarioService()
        for detalle in detalles:
            cantidad = cantidad_entera(detalle.cantidad)
            costo = dinero(detalle.costo_unitario, "costo unitario")
            if cantidad <= 0 or costo < CERO:
                raise ReglaNegocioError(
                    "La cantidad o el costo de un detalle de compra no es válido."
                )
            subtotal_calculado += dinero(cantidad * costo)
            lote = inventario.registrar_entrada(
                producto_id=detalle.producto_id,
                cantidad=cantidad,
                costo_unitario=costo,
                usuario=usuario,
                fecha_ingreso=fecha_recepcion,
                fecha_caducidad=caducidades.get(detalle.pk),
                compra=compra,
            )
            detalle.lote = lote
            detalle.save(update_fields=("lote",))
        if dinero(subtotal_calculado) != dinero(compra.subtotal, "subtotal de compra"):
            raise ReglaNegocioError(
                "El subtotal de compra no coincide con el total de sus detalles."
            )

        compra.fecha_recepcion = fecha_recepcion
        compra.estado = EstadoCompraChoices.RECIBIDA
        compra.save(update_fields=("fecha_recepcion", "estado"))
        ContabilidadService().contabilizar_compra(compra, usuario)
        return Compra.objects.select_related("asiento", "proveedor").get(pk=compra.pk)
