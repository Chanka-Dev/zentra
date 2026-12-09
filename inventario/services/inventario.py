from dataclasses import dataclass
from datetime import date, timedelta
from uuid import uuid4

from django.db import transaction
from django.db.models import F, Q, Sum
from django.utils import timezone

from core.exceptions import ReglaNegocioError
from core.models import Usuario
from inventario.models import (
    EstadoLoteChoices,
    LoteInventario,
    MovimientoInventario,
    Producto,
    TipoMovimientoChoices,
)
from core.services.money import CERO, cantidad_entera, dinero


@dataclass(frozen=True)
class ConsumoLote:
    lote: LoteInventario
    cantidad: int

    @property
    def costo_unitario(self):
        return dinero(self.lote.costo_unitario, "costo unitario")

    @property
    def costo_total(self):
        return dinero(self.cantidad * self.costo_unitario, "costo total")


class InventarioService:
    @staticmethod
    def calcular_asignaciones_peps(cantidad, lotes):
        cantidad = cantidad_entera(cantidad)
        if cantidad <= 0:
            raise ReglaNegocioError("La cantidad a consumir debe ser mayor que cero.")

        restante = cantidad
        asignaciones = []
        for lote in lotes:
            disponible = cantidad_entera(lote.cantidad_actual, "stock del lote")
            if disponible < 0:
                raise ReglaNegocioError("Un lote no puede tener stock negativo.")
            if disponible == 0:
                continue

            consumido = min(restante, disponible)
            asignaciones.append(ConsumoLote(lote=lote, cantidad=consumido))
            restante -= consumido
            if restante == 0:
                break

        if restante:
            raise ReglaNegocioError(
                f"Stock insuficiente. Faltan {restante} unidades para completar la operación."
            )

        return asignaciones

    @staticmethod
    def _actualizar_stock_producto(producto_id):
        stock = (
            LoteInventario.objects.filter(
                producto_id=producto_id,
                estado=EstadoLoteChoices.DISPONIBLE,
            )
            .aggregate(total=Sum("cantidad_actual"))["total"]
            or 0
        )
        Producto.objects.filter(pk=producto_id).update(stock=stock)

    @staticmethod
    def _numero_lote(producto_id, fecha_ingreso):
        return f"LOTE-{producto_id}-{fecha_ingreso:%Y%m%d}-{uuid4().hex[:8].upper()}"

    @transaction.atomic
    def registrar_entrada(
        self,
        *,
        producto_id,
        cantidad,
        costo_unitario,
        usuario: Usuario,
        fecha_ingreso: date | None = None,
        fecha_caducidad: date | None = None,
        compra=None,
        sucursal=None,
        numero_lote: str | None = None,
    ):
        cantidad = cantidad_entera(cantidad)
        costo_unitario = dinero(costo_unitario, "costo unitario")
        if cantidad <= 0:
            raise ReglaNegocioError("La cantidad ingresada debe ser mayor que cero.")
        if costo_unitario < CERO:
            raise ReglaNegocioError("El costo unitario no puede ser negativo.")

        fecha_ingreso = fecha_ingreso or timezone.localdate()
        try:
            producto = Producto.objects.select_for_update().get(pk=producto_id)
        except Producto.DoesNotExist as exc:
            raise ReglaNegocioError("El producto indicado no existe.") from exc
        if not producto.activo:
            raise ReglaNegocioError("No se puede ingresar stock de un producto inactivo.")

        sucursal = sucursal or (compra.sucursal if compra else None) or usuario.sucursal
        if fecha_caducidad and fecha_caducidad < fecha_ingreso:
            raise ReglaNegocioError("La fecha de caducidad no puede preceder al ingreso.")
        if fecha_caducidad is None and producto.perecedero:
            if producto.dias_caducidad:
                fecha_caducidad = fecha_ingreso + timedelta(days=producto.dias_caducidad)
            else:
                raise ReglaNegocioError(
                    f"El producto perecedero {producto.nombre} requiere fecha de caducidad."
                )

        lote = LoteInventario.objects.create(
            numero_lote=numero_lote or self._numero_lote(producto.pk, fecha_ingreso),
            fecha_ingreso=fecha_ingreso,
            fecha_caducidad=fecha_caducidad,
            cantidad_inicial=cantidad,
            cantidad_actual=cantidad,
            costo_unitario=costo_unitario,
            estado=EstadoLoteChoices.DISPONIBLE,
            producto=producto,
            sucursal=sucursal,
            compra=compra,
        )
        MovimientoInventario.objects.create(
            tipo_movimiento=TipoMovimientoChoices.ENTRADA,
            cantidad=cantidad,
            fecha_movimiento=timezone.now(),
            costo_unitario=costo_unitario,
            referencia="compra" if compra else "ingreso",
            referencia_id=compra.pk if compra else None,
            lote=lote,
            usuario=usuario,
        )
        self._actualizar_stock_producto(producto.pk)
        return lote

    @transaction.atomic
    def consumir_peps(
        self,
        *,
        producto_id,
        cantidad,
        usuario: Usuario,
        referencia: str,
        referencia_id: int,
        sucursal=None,
    ):
        cantidad = cantidad_entera(cantidad)
        if cantidad <= 0:
            raise ReglaNegocioError("La cantidad a vender debe ser mayor que cero.")

        try:
            producto = Producto.objects.select_for_update().get(pk=producto_id)
        except Producto.DoesNotExist as exc:
            raise ReglaNegocioError("El producto indicado no existe.") from exc
        if not producto.activo:
            raise ReglaNegocioError("No se puede vender un producto inactivo.")

        sucursal = sucursal or usuario.sucursal
        hoy = timezone.localdate()
        lotes_query = LoteInventario.objects.select_for_update().filter(
            producto=producto,
            estado=EstadoLoteChoices.DISPONIBLE,
            cantidad_actual__gt=0,
        )
        if sucursal is not None:
            lotes_query = lotes_query.filter(sucursal=sucursal)
        lotes = list(
            lotes_query.filter(Q(fecha_caducidad__isnull=True) | Q(fecha_caducidad__gte=hoy))
            .order_by(
                "fecha_ingreso",
                F("fecha_caducidad").asc(nulls_last=True),
                "pk",
            )
        )
        asignaciones = self.calcular_asignaciones_peps(cantidad, lotes)

        for asignacion in asignaciones:
            lote = asignacion.lote
            lote.cantidad_actual -= asignacion.cantidad
            if lote.cantidad_actual == 0:
                lote.estado = EstadoLoteChoices.NO_DISPONIBLE
            lote.save(update_fields=("cantidad_actual", "estado"))
            MovimientoInventario.objects.create(
                tipo_movimiento=TipoMovimientoChoices.SALIDA,
                cantidad=-asignacion.cantidad,
                fecha_movimiento=timezone.now(),
                costo_unitario=lote.costo_unitario,
                referencia=referencia,
                referencia_id=referencia_id,
                lote=lote,
                usuario=usuario,
            )

        self._actualizar_stock_producto(producto.pk)
        return asignaciones

    @transaction.atomic
    def registrar_merma(self, *, lote_id, cantidad, motivo, usuario: Usuario):
        cantidad = cantidad_entera(cantidad)
        motivo = (motivo or "").strip()
        if cantidad <= 0:
            raise ReglaNegocioError("La cantidad de merma debe ser mayor que cero.")
        if not motivo:
            raise ReglaNegocioError("La merma requiere un motivo.")

        lote_previo = LoteInventario.objects.only("producto_id").get(pk=lote_id)
        Producto.objects.select_for_update().get(pk=lote_previo.producto_id)
        lote = LoteInventario.objects.select_for_update().get(pk=lote_id)
        if cantidad > lote.cantidad_actual:
            raise ReglaNegocioError("La merma supera la cantidad disponible en el lote.")

        lote.cantidad_actual -= cantidad
        if lote.cantidad_actual == 0:
            lote.estado = EstadoLoteChoices.NO_DISPONIBLE
        lote.save(update_fields=("cantidad_actual", "estado"))
        movimiento = MovimientoInventario.objects.create(
            tipo_movimiento=TipoMovimientoChoices.MERMA,
            cantidad=-cantidad,
            fecha_movimiento=timezone.now(),
            costo_unitario=lote.costo_unitario,
            observaciones=motivo,
            lote=lote,
            usuario=usuario,
        )
        self._actualizar_stock_producto(lote.producto_id)
        return movimiento

    @transaction.atomic
    def ajustar_lote(self, *, lote_id, nueva_cantidad, motivo, usuario: Usuario):
        nueva_cantidad = cantidad_entera(nueva_cantidad, "nueva cantidad")
        motivo = (motivo or "").strip()
        if nueva_cantidad < 0:
            raise ReglaNegocioError("La nueva cantidad no puede ser negativa.")
        if not motivo:
            raise ReglaNegocioError("El ajuste requiere un motivo.")

        lote_previo = LoteInventario.objects.only("producto_id").get(pk=lote_id)
        Producto.objects.select_for_update().get(pk=lote_previo.producto_id)
        lote = LoteInventario.objects.select_for_update().get(pk=lote_id)
        diferencia = nueva_cantidad - lote.cantidad_actual
        if diferencia == 0:
            raise ReglaNegocioError("La nueva cantidad coincide con el stock actual.")

        lote.cantidad_actual = nueva_cantidad
        lote.estado = (
            EstadoLoteChoices.DISPONIBLE if nueva_cantidad else EstadoLoteChoices.NO_DISPONIBLE
        )
        lote.save(update_fields=("cantidad_actual", "estado"))
        movimiento = MovimientoInventario.objects.create(
            tipo_movimiento=TipoMovimientoChoices.AJUSTE,
            cantidad=diferencia,
            fecha_movimiento=timezone.now(),
            costo_unitario=lote.costo_unitario,
            observaciones=motivo,
            lote=lote,
            usuario=usuario,
        )
        self._actualizar_stock_producto(lote.producto_id)
        return movimiento

    @staticmethod
    def stock_fisico(producto_id):
        return (
            LoteInventario.objects.filter(
                producto_id=producto_id,
                estado=EstadoLoteChoices.DISPONIBLE,
            ).aggregate(total=Sum("cantidad_actual"))["total"]
            or 0
        )

    @staticmethod
    def stock_vendible(producto_id, hoy=None):
        hoy = hoy or timezone.localdate()
        return (
            LoteInventario.objects.filter(
                producto_id=producto_id,
                estado=EstadoLoteChoices.DISPONIBLE,
                cantidad_actual__gt=0,
            )
            .filter(Q(fecha_caducidad__isnull=True) | Q(fecha_caducidad__gte=hoy))
            .aggregate(total=Sum("cantidad_actual"))["total"]
            or 0
        )

    @staticmethod
    def lotes_por_vencer(dias=7, hoy=None):
        dias = cantidad_entera(dias, "días de alerta")
        if dias < 0:
            raise ReglaNegocioError("Los días de alerta no pueden ser negativos.")
        hoy = hoy or timezone.localdate()
        return (
            LoteInventario.objects.filter(
                estado=EstadoLoteChoices.DISPONIBLE,
                cantidad_actual__gt=0,
                fecha_caducidad__range=(hoy, hoy + timedelta(days=dias)),
            )
            .select_related("producto")
            .order_by("fecha_caducidad", "fecha_ingreso")
        )

    @staticmethod
    def mermas_vencidas(hoy=None):
        hoy = hoy or timezone.localdate()
        return (
            LoteInventario.objects.filter(
                estado=EstadoLoteChoices.DISPONIBLE,
                cantidad_actual__gt=0,
                fecha_caducidad__lt=hoy,
            )
            .select_related("producto")
            .order_by("fecha_caducidad", "pk")
        )
