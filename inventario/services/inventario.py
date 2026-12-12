from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation
from uuid import uuid4

from django.db import transaction
from django.db.models import F, Q, Sum
from django.utils import timezone

from cartera.models import Proveedor
from core.exceptions import ReglaNegocioError

from ..models import (
    EstadoLoteChoices,
    LoteInventario,
    MovimientoInventario,
    Producto,
    TipoMovimientoChoices,
)


@dataclass(frozen=True)
class ConsumoLote:
    lote: LoteInventario
    cantidad: Decimal


def _decimal_positivo(valor, campo, decimales, *, permitir_cero=False):
    try:
        resultado = Decimal(str(valor))
        cuantizado = resultado.quantize(Decimal(1).scaleb(-decimales))
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise ReglaNegocioError(f"El campo {campo} debe ser un número válido.") from exc
    if not resultado.is_finite() or resultado != cuantizado:
        raise ReglaNegocioError(f"El campo {campo} admite hasta {decimales} decimales.")
    if resultado < 0 or (resultado == 0 and not permitir_cero):
        operador = "no puede ser negativo" if permitir_cero else "debe ser mayor que cero"
        raise ReglaNegocioError(f"El campo {campo} {operador}.")
    return cuantizado


class InventarioService:
    @staticmethod
    def actualizar_stock(producto_id):
        stock = LoteInventario.objects.filter(
            producto_id=producto_id,
            estado=EstadoLoteChoices.DISPONIBLE,
            cantidad_actual__gt=0,
        ).filter(
            Q(fecha_caducidad__isnull=True) | Q(fecha_caducidad__gte=timezone.localdate())
        ).aggregate(total=Sum("cantidad_actual"))["total"] or Decimal("0.000")
        Producto.objects.filter(pk=producto_id).update(stock=stock)
        return stock

    @staticmethod
    def _registrar_movimiento(
        *,
        lote,
        tipo,
        cantidad,
        usuario,
        motivo=None,
        referencia=None,
        ref_id=None,
    ):
        return MovimientoInventario.objects.create(
            lote=lote,
            tipo_movimiento=tipo,
            cantidad=cantidad,
            fecha_movimiento=timezone.now(),
            costo_unitario=lote.costo_unitario,
            observaciones=motivo,
            referencia=referencia,
            referencia_id=ref_id,
            usuario=usuario,
        )

    @transaction.atomic
    def registrar_entrada(
        self,
        *,
        producto_id,
        cantidad,
        costo_unitario,
        usuario,
        fecha_ingreso: date | None = None,
        fecha_caducidad: date | None = None,
        compra=None,
        proveedor_id=None,
    ):
        try:
            producto = Producto.objects.select_for_update().get(pk=producto_id)
        except Producto.DoesNotExist as exc:
            raise ReglaNegocioError("El producto indicado no existe.") from exc
        if not producto.activo:
            raise ReglaNegocioError("No se puede ingresar stock de un producto inactivo.")
        cantidad = _decimal_positivo(cantidad, "cantidad", 3)
        costo_unitario = _decimal_positivo(
            costo_unitario,
            "costo unitario",
            2,
            permitir_cero=True,
        )
        proveedor = None
        if proveedor_id is not None:
            try:
                proveedor = Proveedor.objects.get(pk=proveedor_id, activo=True)
            except Proveedor.DoesNotExist as exc:
                raise ReglaNegocioError("El proveedor no existe o está inactivo.") from exc
        if cantidad >= Decimal("1000000000") or costo_unitario >= Decimal("1000000000000"):
            raise ReglaNegocioError("La cantidad o el costo exceden el máximo permitido.")
        fecha_ingreso = fecha_ingreso or timezone.localdate()
        if fecha_caducidad and fecha_caducidad < fecha_ingreso:
            raise ReglaNegocioError("La caducidad no puede preceder a la fecha de ingreso.")
        if producto.perecedero and fecha_caducidad is None:
            if not producto.dias_caducidad:
                raise ReglaNegocioError("El producto perecedero requiere fecha de caducidad.")
            fecha_caducidad = fecha_ingreso + timedelta(days=producto.dias_caducidad)

        numero = f"LOT-{producto.pk}-{fecha_ingreso:%Y%m%d}-{uuid4().hex[:8].upper()}"
        lote = LoteInventario.objects.create(
            producto=producto,
            proveedor=proveedor,
            compra=compra,
            numero_lote=numero,
            fecha_ingreso=fecha_ingreso,
            fecha_caducidad=fecha_caducidad,
            cantidad_inicial=cantidad,
            cantidad_actual=cantidad,
            costo_unitario=costo_unitario,
            estado=EstadoLoteChoices.DISPONIBLE,
        )
        self._registrar_movimiento(
            lote=lote,
            tipo=TipoMovimientoChoices.ENTRADA,
            cantidad=cantidad,
            usuario=usuario,
            referencia="compra" if compra else "ingreso",
            ref_id=compra.pk if compra else None,
        )
        self.actualizar_stock(producto.pk)
        return lote

    @transaction.atomic
    def consumir_peps(self, *, producto_id, cantidad, usuario, referencia, referencia_id):
        try:
            producto = Producto.objects.select_for_update().get(pk=producto_id, activo=True)
        except Producto.DoesNotExist as exc:
            raise ReglaNegocioError("El producto no existe o está inactivo.") from exc
        cantidad = _decimal_positivo(cantidad, "cantidad", 3)
        if cantidad >= Decimal("1000000000"):
            raise ReglaNegocioError("La cantidad excede el máximo permitido.")

        hoy = timezone.localdate()
        lotes = list(
            LoteInventario.objects.select_for_update()
            .filter(
                producto=producto,
                estado=EstadoLoteChoices.DISPONIBLE,
                cantidad_actual__gt=0,
            )
            .filter(Q(fecha_caducidad__isnull=True) | Q(fecha_caducidad__gte=hoy))
            .order_by("fecha_ingreso", F("fecha_caducidad").asc(nulls_last=True), "pk")
        )
        if sum((lote.cantidad_actual for lote in lotes), Decimal("0")) < cantidad:
            raise ReglaNegocioError(f"Stock insuficiente para {producto.nombre}.")

        restante = cantidad
        asignaciones = []
        for lote in lotes:
            consumido = min(restante, lote.cantidad_actual)
            if not consumido:
                continue
            lote.cantidad_actual -= consumido
            if lote.cantidad_actual == 0:
                lote.estado = EstadoLoteChoices.NO_DISPONIBLE
            lote.save(update_fields=("cantidad_actual", "estado", "modificado"))
            self._registrar_movimiento(
                lote=lote,
                tipo=TipoMovimientoChoices.SALIDA,
                cantidad=-consumido,
                usuario=usuario,
                referencia=referencia,
                ref_id=referencia_id,
            )
            asignaciones.append(ConsumoLote(lote=lote, cantidad=consumido))
            restante -= consumido
            if restante == 0:
                break
        self.actualizar_stock(producto.pk)
        return asignaciones

    @transaction.atomic
    def reponer_lote(self, *, lote_id, cantidad, usuario, referencia, referencia_id):
        lote = LoteInventario.objects.select_for_update().get(pk=lote_id)
        cantidad = _decimal_positivo(cantidad, "cantidad", 3)
        if cantidad >= Decimal("1000000000"):
            raise ReglaNegocioError("La cantidad excede el máximo permitido.")
        lote.cantidad_actual += cantidad
        lote.estado = (
            EstadoLoteChoices.NO_DISPONIBLE
            if lote.fecha_caducidad and lote.fecha_caducidad < timezone.localdate()
            else EstadoLoteChoices.DISPONIBLE
        )
        lote.save(update_fields=("cantidad_actual", "estado", "modificado"))
        movimiento = self._registrar_movimiento(
            lote=lote,
            tipo=TipoMovimientoChoices.AJUSTE,
            cantidad=cantidad,
            usuario=usuario,
            motivo="Reversión de operación anulada",
            referencia=referencia,
            ref_id=referencia_id,
        )
        self.actualizar_stock(lote.producto_id)
        return movimiento

    @transaction.atomic
    def ajustar_lote(self, *, lote_id, nueva_cantidad, motivo, usuario):
        lote = LoteInventario.objects.select_for_update().select_related("producto").get(pk=lote_id)
        nueva_cantidad = _decimal_positivo(
            nueva_cantidad,
            "cantidad",
            3,
            permitir_cero=True,
        )
        motivo = (motivo or "").strip()
        if nueva_cantidad >= Decimal("1000000000") or not motivo:
            raise ReglaNegocioError("La cantidad excede el máximo o falta el motivo.")
        diferencia = nueva_cantidad - lote.cantidad_actual
        if diferencia == 0:
            raise ReglaNegocioError("La cantidad indicada coincide con la actual.")
        lote.cantidad_actual = nueva_cantidad
        lote.estado = (
            EstadoLoteChoices.DISPONIBLE if nueva_cantidad else EstadoLoteChoices.NO_DISPONIBLE
        )
        lote.save(update_fields=("cantidad_actual", "estado", "modificado"))
        movimiento = self._registrar_movimiento(
            lote=lote,
            tipo=TipoMovimientoChoices.AJUSTE,
            cantidad=diferencia,
            usuario=usuario,
            motivo=motivo,
        )
        self.actualizar_stock(lote.producto_id)
        return movimiento

    @transaction.atomic
    def registrar_merma(self, *, lote_id, motivo, usuario):
        lote = LoteInventario.objects.select_for_update().get(pk=lote_id)
        motivo = (motivo or "").strip()
        if not motivo:
            raise ReglaNegocioError("La merma requiere un motivo.")
        if lote.cantidad_actual <= 0:
            raise ReglaNegocioError("El lote no tiene stock disponible.")
        cantidad = lote.cantidad_actual
        lote.cantidad_actual = Decimal("0.000")
        lote.estado = EstadoLoteChoices.NO_DISPONIBLE
        lote.save(update_fields=("cantidad_actual", "estado", "modificado"))
        movimiento = self._registrar_movimiento(
            lote=lote,
            tipo=TipoMovimientoChoices.MERMA,
            cantidad=-cantidad,
            usuario=usuario,
            motivo=motivo,
        )
        self.actualizar_stock(lote.producto_id)
        return movimiento
