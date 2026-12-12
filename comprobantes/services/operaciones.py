from datetime import date
from decimal import Decimal, InvalidOperation
from uuid import uuid4

from django.db import transaction
from django.utils import timezone

from cartera.models import Cliente, Proveedor
from core.exceptions import ReglaNegocioError
from cuentas.models import TipoCuentaChoices
from inventario.models import Producto
from inventario.services.inventario import InventarioService

from ..models import (
    CategoriaGasto,
    Compra,
    DetalleCompra,
    DetalleVenta,
    EstadoAsientoChoices,
    EstadoCompraChoices,
    EstadoContableChoices,
    EstadoGastoChoices,
    GastoOperativo,
    TipoPagoChoices,
    Venta,
)
from .contabilidad import ContabilidadService, dinero

CANTIDAD_MIL = Decimal("0.001")


def _cantidad(valor):
    try:
        cantidad = Decimal(str(valor))
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise ReglaNegocioError("La cantidad debe ser un número válido.") from exc
    if not cantidad.is_finite() or cantidad <= 0:
        raise ReglaNegocioError("La cantidad debe ser mayor que cero.")
    if cantidad >= Decimal("1000000000"):
        raise ReglaNegocioError("La cantidad excede el máximo permitido.")
    try:
        redondeada = cantidad.quantize(CANTIDAD_MIL)
    except InvalidOperation as exc:
        raise ReglaNegocioError("La cantidad admite hasta tres decimales.") from exc
    if redondeada != cantidad:
        raise ReglaNegocioError("La cantidad admite hasta tres decimales.")
    return cantidad


def _fecha(valor):
    if isinstance(valor, date):
        return valor
    try:
        return date.fromisoformat(valor)
    except (TypeError, ValueError) as exc:
        raise ReglaNegocioError("La fecha debe tener formato YYYY-MM-DD.") from exc


def _preparar_detalles_compra(detalles):
    if not isinstance(detalles, list) or not detalles:
        raise ReglaNegocioError("La compra debe incluir al menos un detalle.")
    productos = {}
    subtotal = Decimal("0.00")
    lineas = []
    for item in detalles:
        try:
            producto_id = int(item["producto_id"])
            producto = productos.get(producto_id)
            if producto is None:
                producto = Producto.objects.get(pk=producto_id, activo=True)
                productos[producto_id] = producto
            cantidad = _cantidad(item["cantidad"])
            costo = dinero(item["costo_unitario"], "costo unitario")
        except (KeyError, TypeError, ValueError, Producto.DoesNotExist) as exc:
            raise ReglaNegocioError("Un detalle de compra contiene datos inválidos.") from exc
        if costo < 0:
            raise ReglaNegocioError("El costo unitario no puede ser negativo.")
        importe = dinero(cantidad * costo, "subtotal del detalle")
        subtotal += importe
        lineas.append((producto, cantidad, costo, importe))
    subtotal = dinero(subtotal, "subtotal")
    if subtotal <= 0:
        raise ReglaNegocioError("El subtotal de compra debe ser mayor que cero.")
    return lineas, subtotal


class ComprasService:
    @transaction.atomic
    def crear_compra(self, *, proveedor_id, fecha, usuario, detalles, impuestos=0, **extra):
        try:
            proveedor = Proveedor.objects.select_for_update().get(pk=proveedor_id, activo=True)
        except (Proveedor.DoesNotExist, TypeError, ValueError) as exc:
            raise ReglaNegocioError("El proveedor no existe o está inactivo.") from exc
        fecha = _fecha(fecha)
        numero_factura = extra.get("numero_factura")
        if numero_factura is not None:
            if not isinstance(numero_factura, str) or len(numero_factura) > 50:
                raise ReglaNegocioError("El número de factura admite hasta 50 caracteres.")
            numero_factura = numero_factura.strip() or None
        lineas, subtotal = _preparar_detalles_compra(detalles)
        impuestos = dinero(impuestos, "impuestos")
        if impuestos < 0:
            raise ReglaNegocioError("Los impuestos no pueden ser negativos.")
        total = dinero(subtotal + impuestos, "total")
        numero_compra = f"COMP-{fecha:%Y%m%d}-{uuid4().hex[:8].upper()}"
        compra = Compra.objects.create(
            numero_compra=numero_compra,
            numero_factura=numero_factura,
            proveedor=proveedor,
            usuario=usuario,
            fecha=fecha,
            subtotal=subtotal,
            impuestos=impuestos,
            credito_fiscal=impuestos,
            total=total,
            observaciones=extra.get("observaciones"),
            estado=EstadoCompraChoices.PENDIENTE,
            estado_contable=EstadoContableChoices.NO_CONTABILIZADO,
        )
        DetalleCompra.objects.bulk_create(
            [
                DetalleCompra(
                    compra=compra,
                    producto=producto,
                    cantidad=cantidad,
                    costo_unitario=costo,
                    subtotal=importe,
                )
                for producto, cantidad, costo, importe in lineas
            ]
        )
        return compra

    @transaction.atomic
    def actualizar_compra(self, compra_id, *, proveedor_id, fecha, detalles, impuestos=0, **extra):
        compra = Compra.objects.select_for_update().get(pk=compra_id)
        try:
            proveedor = Proveedor.objects.select_for_update().get(pk=proveedor_id, activo=True)
        except (Proveedor.DoesNotExist, TypeError, ValueError) as exc:
            raise ReglaNegocioError("El proveedor indicado no existe o está inactivo.") from exc
        if (
            compra.estado != EstadoCompraChoices.PENDIENTE
            or compra.detalles.filter(lote__isnull=False).exists()
        ):
            raise ReglaNegocioError("Solo se pueden editar compras pendientes sin recepción.")
        fecha = _fecha(fecha)
        numero_factura = extra.get("numero_factura")
        if numero_factura is not None:
            if not isinstance(numero_factura, str) or len(numero_factura) > 50:
                raise ReglaNegocioError("El número de factura admite hasta 50 caracteres.")
            numero_factura = numero_factura.strip() or None
        lineas, subtotal = _preparar_detalles_compra(detalles)
        detalles_existentes = list(compra.detalles.select_for_update().order_by("pk"))
        if len(detalles_existentes) != len(lineas):
            raise ReglaNegocioError("La edición debe conservar la cantidad de líneas de la compra.")
        impuestos = dinero(impuestos, "impuestos")
        if impuestos < 0:
            raise ReglaNegocioError("Los impuestos no pueden ser negativos.")
        compra.proveedor = proveedor
        compra.fecha = fecha
        compra.numero_factura = numero_factura
        compra.observaciones = extra.get("observaciones")
        compra.subtotal = subtotal
        compra.impuestos = impuestos
        compra.credito_fiscal = impuestos
        compra.total = dinero(subtotal + impuestos)
        compra.save(
            update_fields=(
                "proveedor",
                "fecha",
                "numero_factura",
                "observaciones",
                "subtotal",
                "impuestos",
                "credito_fiscal",
                "total",
                "modificado",
            )
        )
        for detalle, (producto, cantidad, costo, importe) in zip(
            detalles_existentes,
            lineas,
            strict=True,
        ):
            detalle.producto = producto
            detalle.cantidad = cantidad
            detalle.costo_unitario = costo
            detalle.subtotal = importe
            detalle.save(
                update_fields=("producto", "cantidad", "costo_unitario", "subtotal", "modificado")
            )
        return compra

    @transaction.atomic
    def recibir_compra(self, *, compra_id, usuario, fecha_recepcion=None, caducidades=None):
        compra = (
            Compra.objects.select_for_update()
            .select_related("proveedor", "usuario")
            .get(pk=compra_id)
        )
        if compra.estado != EstadoCompraChoices.PENDIENTE:
            raise ReglaNegocioError("Solo se pueden recibir compras pendientes.")
        detalles = list(
            compra.detalles.select_for_update().select_related("producto").order_by("pk")
        )
        if not detalles:
            raise ReglaNegocioError("No se puede recibir una compra sin detalles.")
        if any(detalle.lote_id for detalle in detalles):
            raise ReglaNegocioError("La compra ya tiene lotes asociados.")

        fecha_recepcion = _fecha(fecha_recepcion) if fecha_recepcion else timezone.localdate()
        if fecha_recepcion < compra.fecha:
            raise ReglaNegocioError("La recepción no puede preceder a la fecha de compra.")
        if caducidades is None:
            caducidades = {}
        if not isinstance(caducidades, dict):
            raise ReglaNegocioError("Las fechas de caducidad deben enviarse como un objeto.")
        inventario = InventarioService()
        for detalle in detalles:
            fecha_caducidad = caducidades.get(str(detalle.pk))
            lote = inventario.registrar_entrada(
                producto_id=detalle.producto_id,
                cantidad=detalle.cantidad,
                costo_unitario=detalle.costo_unitario,
                usuario=usuario,
                fecha_ingreso=fecha_recepcion,
                fecha_caducidad=_fecha(fecha_caducidad) if fecha_caducidad else None,
                compra=compra,
                proveedor_id=compra.proveedor_id,
            )
            detalle.lote = lote
            detalle.save(update_fields=("lote", "modificado"))
        compra.fecha_recepcion = fecha_recepcion
        compra.estado = EstadoCompraChoices.RECIBIDA
        compra.save(update_fields=("fecha_recepcion", "estado", "modificado"))
        ContabilidadService().contabilizar_compra(compra, usuario)
        return compra

    @transaction.atomic
    def cancelar_compra(self, compra_id):
        compra = Compra.objects.select_for_update().get(pk=compra_id)
        if compra.estado != EstadoCompraChoices.PENDIENTE:
            raise ReglaNegocioError("Solo se pueden cancelar compras pendientes.")
        compra.estado = EstadoCompraChoices.CANCELADA
        compra.save(update_fields=("estado", "modificado"))
        return compra


class VentasService:
    @transaction.atomic
    def registrar_venta(
        self,
        *,
        items,
        usuario,
        tipo_pago=TipoPagoChoices.EFECTIVO,
        efectivo_recibido=None,
        cliente_id=None,
        tipo_comprobante="factura",
        fecha_hora=None,
        observaciones=None,
    ):
        if not isinstance(items, list) or not items:
            raise ReglaNegocioError("La venta debe incluir al menos un producto.")
        if tipo_pago not in TipoPagoChoices.values:
            raise ReglaNegocioError("El tipo de pago no es válido.")
        productos = {}
        normalizados = []
        subtotal = Decimal("0.00")
        descuento_total = Decimal("0.00")
        for item in items:
            try:
                producto_id = int(item["producto_id"])
                producto = productos.get(producto_id)
                if producto is None:
                    producto = Producto.objects.select_for_update().get(
                        pk=producto_id,
                        activo=True,
                    )
                    productos[producto_id] = producto
                cantidad = _cantidad(item["cantidad"])
                precio = dinero(item["precio_unitario"], "precio unitario")
                descuento = dinero(item.get("descuento_unitario", 0), "descuento unitario")
            except (KeyError, TypeError, ValueError, Producto.DoesNotExist) as exc:
                raise ReglaNegocioError("Un detalle de venta contiene datos inválidos.") from exc
            if precio < 0 or descuento < 0 or descuento > precio:
                raise ReglaNegocioError("El precio o descuento de un detalle no es válido.")
            subtotal += dinero(cantidad * (precio - descuento))
            descuento_total += dinero(cantidad * descuento)
            normalizados.append((producto, cantidad, precio, descuento))

        subtotal = dinero(subtotal)
        subtotal, iva, it, total = ContabilidadService.calcular_impuestos_venta(subtotal)
        efectivo = (
            dinero(efectivo_recibido, "efectivo recibido")
            if efectivo_recibido is not None
            else None
        )
        if tipo_pago == TipoPagoChoices.EFECTIVO:
            if efectivo is None or efectivo < total:
                raise ReglaNegocioError("El efectivo recibido debe cubrir el total de la venta.")
        elif efectivo is not None:
            raise ReglaNegocioError(
                "El efectivo recibido solo debe enviarse para pagos en efectivo."
            )

        cliente = None
        if cliente_id is not None:
            try:
                cliente = Cliente.objects.get(pk=cliente_id, activo=True)
            except (Cliente.DoesNotExist, TypeError, ValueError) as exc:
                raise ReglaNegocioError("El cliente no existe o está inactivo.") from exc

        if tipo_comprobante not in {"factura", "nota_venta"}:
            raise ReglaNegocioError("El tipo de comprobante no es válido.")
        fecha_hora = fecha_hora or timezone.now()
        numero_comprobante = f"VTA-{fecha_hora:%Y%m%d}-{uuid4().hex[:8].upper()}"
        venta = Venta.objects.create(
            fecha_hora=fecha_hora,
            tipo_comprobante=tipo_comprobante,
            numero_comprobante=numero_comprobante,
            subtotal=subtotal,
            iva=iva,
            it=it,
            descuento=dinero(descuento_total),
            total=total,
            tipo_pago=tipo_pago,
            efectivo_recibido=efectivo,
            cambio=dinero(efectivo - total) if efectivo is not None else None,
            observaciones=observaciones,
            estado_contable=EstadoContableChoices.NO_CONTABILIZADO,
            usuario=usuario,
            cliente=cliente,
        )

        inventario = InventarioService()
        detalles = []
        for producto, cantidad, precio, descuento in normalizados:
            lotes = inventario.consumir_peps(
                producto_id=producto.pk,
                cantidad=cantidad,
                usuario=usuario,
                referencia="venta",
                referencia_id=venta.pk,
            )
            for consumo in lotes:
                detalles.append(
                    DetalleVenta(
                        venta=venta,
                        producto=producto,
                        lote=consumo.lote,
                        cantidad=consumo.cantidad,
                        precio_unitario=precio,
                        costo_unitario=consumo.lote.costo_unitario,
                        descuento_unitario=descuento,
                        subtotal=dinero(consumo.cantidad * (precio - descuento)),
                    )
                )
        DetalleVenta.objects.bulk_create(detalles)
        ContabilidadService().contabilizar_venta(venta, usuario)
        return venta

    @transaction.atomic
    def anular_venta(self, venta_id, usuario):
        venta = Venta.objects.select_for_update().select_related("asiento").get(pk=venta_id)
        if (
            venta.estado_contable != EstadoContableChoices.CONTABILIZADO
            or not venta.asiento_id
            or venta.asiento.estado != EstadoAsientoChoices.CONTABILIZADO
        ):
            raise ReglaNegocioError("Solo se pueden anular ventas contabilizadas.")
        detalles = list(venta.detalles.select_for_update().order_by("pk"))
        if not detalles or any(detalle.lote_id is None for detalle in detalles):
            raise ReglaNegocioError("La venta no tiene lotes trazables para restituir.")
        for detalle in detalles:
            InventarioService().reponer_lote(
                lote_id=detalle.lote_id,
                cantidad=detalle.cantidad,
                usuario=usuario,
                referencia="anulacion_venta",
                referencia_id=venta.pk,
            )
        venta.asiento.estado = EstadoAsientoChoices.ANULADO
        venta.asiento.save(update_fields=("estado", "modificado"))
        venta.estado_contable = EstadoContableChoices.ANULADO
        venta.save(update_fields=("estado_contable", "modificado"))
        return venta


class GastosService:
    @transaction.atomic
    def crear_gasto(
        self,
        *,
        categoria_gasto_id,
        descripcion,
        monto,
        fecha_gasto,
        usuario,
        proveedor_id=None,
        tipo_comprobante=None,
    ):
        try:
            categoria = (
                CategoriaGasto.objects.select_for_update()
                .select_related("cuenta")
                .get(
                    pk=categoria_gasto_id,
                    activa=True,
                )
            )
        except (CategoriaGasto.DoesNotExist, TypeError, ValueError) as exc:
            raise ReglaNegocioError("La categoría de gasto no existe o está inactiva.") from exc
        cuenta = categoria.cuenta
        if (
            cuenta is None
            or not cuenta.activa
            or not cuenta.acepta_movimientos
            or cuenta.tipo_cuenta != TipoCuentaChoices.GASTO
        ):
            raise ReglaNegocioError("La categoría requiere una cuenta de gasto activa.")
        if not descripcion or len(descripcion) > 500:
            raise ReglaNegocioError("La descripción debe tener hasta 500 caracteres.")
        monto = dinero(monto, "monto")
        if monto <= 0:
            raise ReglaNegocioError("El monto del gasto debe ser mayor que cero.")
        proveedor = None
        if proveedor_id is not None:
            try:
                proveedor = Proveedor.objects.get(pk=proveedor_id, activo=True)
            except (Proveedor.DoesNotExist, TypeError, ValueError) as exc:
                raise ReglaNegocioError("El proveedor no existe o está inactivo.") from exc
        if tipo_comprobante is not None and (
            not isinstance(tipo_comprobante, str) or len(tipo_comprobante) > 50
        ):
            raise ReglaNegocioError("El tipo de comprobante admite hasta 50 caracteres.")
        fecha_gasto = _fecha(fecha_gasto)
        numero_gasto = f"GAS-{fecha_gasto:%Y%m}-{uuid4().hex[:8].upper()}"
        return GastoOperativo.objects.create(
            numero_gasto=numero_gasto,
            categoria_gasto=categoria,
            cuenta=cuenta,
            descripcion=descripcion,
            monto=monto,
            fecha_gasto=fecha_gasto,
            proveedor=proveedor,
            tipo_comprobante=tipo_comprobante,
            estado=EstadoGastoChoices.PENDIENTE,
            estado_contable=EstadoContableChoices.NO_CONTABILIZADO,
            usuario=usuario,
        )

    @transaction.atomic
    def actualizar_gasto(
        self,
        gasto_id,
        *,
        categoria_gasto_id,
        descripcion,
        monto,
        fecha_gasto,
        proveedor_id=None,
        tipo_comprobante=None,
    ):
        gasto = GastoOperativo.objects.select_for_update().get(pk=gasto_id)
        if gasto.estado != EstadoGastoChoices.PENDIENTE or gasto.asiento_id:
            raise ReglaNegocioError("Solo se pueden editar gastos pendientes.")
        try:
            categoria = CategoriaGasto.objects.select_related("cuenta").get(
                pk=categoria_gasto_id,
                activa=True,
            )
        except (CategoriaGasto.DoesNotExist, TypeError, ValueError) as exc:
            raise ReglaNegocioError("La categoría de gasto no existe o está inactiva.") from exc
        cuenta = categoria.cuenta
        if (
            cuenta is None
            or not cuenta.activa
            or not cuenta.acepta_movimientos
            or cuenta.tipo_cuenta != TipoCuentaChoices.GASTO
        ):
            raise ReglaNegocioError("La categoría requiere una cuenta de gasto activa.")
        if not descripcion or len(descripcion) > 500:
            raise ReglaNegocioError("La descripción debe tener hasta 500 caracteres.")
        monto = dinero(monto, "monto")
        if monto <= 0:
            raise ReglaNegocioError("El monto del gasto debe ser mayor que cero.")
        proveedor = None
        if proveedor_id is not None:
            try:
                proveedor = Proveedor.objects.get(pk=proveedor_id, activo=True)
            except (Proveedor.DoesNotExist, TypeError, ValueError) as exc:
                raise ReglaNegocioError("El proveedor no existe o está inactivo.") from exc
        if tipo_comprobante is not None and (
            not isinstance(tipo_comprobante, str) or len(tipo_comprobante) > 50
        ):
            raise ReglaNegocioError("El tipo de comprobante admite hasta 50 caracteres.")
        gasto.categoria_gasto = categoria
        gasto.cuenta = cuenta
        gasto.descripcion = descripcion
        gasto.monto = monto
        gasto.fecha_gasto = _fecha(fecha_gasto)
        gasto.proveedor = proveedor
        gasto.tipo_comprobante = tipo_comprobante
        gasto.save(
            update_fields=(
                "categoria_gasto",
                "cuenta",
                "descripcion",
                "monto",
                "fecha_gasto",
                "proveedor",
                "tipo_comprobante",
                "modificado",
            )
        )
        return gasto

    @transaction.atomic
    def pagar_gasto(self, gasto_id, usuario):
        gasto = GastoOperativo.objects.select_for_update().get(pk=gasto_id)
        if gasto.estado != EstadoGastoChoices.PENDIENTE:
            raise ReglaNegocioError("Solo se pueden pagar gastos pendientes.")
        gasto.estado = EstadoGastoChoices.PAGADO
        gasto.save(update_fields=("estado", "modificado"))
        ContabilidadService().contabilizar_gasto(gasto, usuario)
        return gasto

    @transaction.atomic
    def cancelar_gasto(self, gasto_id):
        gasto = GastoOperativo.objects.select_for_update().get(pk=gasto_id)
        if gasto.estado != EstadoGastoChoices.PENDIENTE or gasto.asiento_id:
            raise ReglaNegocioError("Solo se pueden cancelar gastos pendientes sin contabilizar.")
        gasto.estado = EstadoGastoChoices.CANCELADO
        gasto.save(update_fields=("estado", "modificado"))
        return gasto
