from collections import defaultdict
from dataclasses import dataclass
from decimal import Decimal

from django.db import connection, transaction
from django.utils import timezone

from core.exceptions import ReglaNegocioError
from core.models import Usuario
from cuentas.models import PlanCuenta
from comprobantes.models import (
    AsientoContable,
    Compra,
    DetalleAsiento,
    DetalleCompra,
    DetalleVenta,
    EstadoAsientoChoices,
    EstadoContableChoices,
    EstadoCompraChoices,
    EstadoGastoChoices,
    GastoOperativo,
    TipoAsientoChoices,
    Venta,
)
from core.services.money import CERO, dinero

IVA = Decimal("0.13")
IT = Decimal("0.03")
UNO = Decimal("1.00")


@dataclass(frozen=True)
class DesgloseImpuestos:
    subtotal: Decimal
    iva: Decimal
    it: Decimal
    total: Decimal


@dataclass(frozen=True)
class LineaAsiento:
    cuenta_id: int
    debe: Decimal
    haber: Decimal
    descripcion: str


class ContabilidadService:
    CUENTA_CAJA = "1.1.1.01"
    CUENTA_INVENTARIO = "1.1.3.02"
    CUENTA_CREDITO_FISCAL_IVA = "1.1.2.06"
    CUENTA_DEBITO_FISCAL_IVA = "2.1.8"
    CUENTA_IT_POR_PAGAR = "2.1.7.04"
    CUENTA_COSTO_VENTAS = "6.1"
    CUENTA_GASTO_IT = "6.4.2.01"
    CUENTA_INGRESO_VENTAS = "5.1.1.01"
    CUENTA_PROVEEDORES = "2.1.1"

    @staticmethod
    def calcular_impuestos_venta(subtotal):
        subtotal = dinero(subtotal, "subtotal")
        if subtotal <= CERO:
            raise ReglaNegocioError("El subtotal de la venta debe ser mayor que cero.")

        iva = dinero(subtotal * IVA, "IVA")
        total = dinero((subtotal + iva) / (UNO - IT), "total de venta")
        it = dinero(total - subtotal - iva, "IT")
        return DesgloseImpuestos(subtotal=subtotal, iva=iva, it=it, total=total)

    @staticmethod
    def calcular_desde_total(total):
        total = dinero(total, "total de venta")
        if total <= CERO:
            raise ReglaNegocioError("El total de venta debe ser mayor que cero.")

        it = dinero(total * IT, "IT")
        subtotal = dinero((total - it) / (UNO + IVA), "subtotal")
        iva = dinero(total - it - subtotal, "IVA")
        return DesgloseImpuestos(subtotal=subtotal, iva=iva, it=it, total=total)

    @staticmethod
    def validar_partidas(lineas):
        if len(lineas) < 2:
            raise ReglaNegocioError("Un asiento debe tener al menos dos partidas.")

        debe_total = CERO
        haber_total = CERO
        for linea in lineas:
            debe = dinero(linea.debe, "debe")
            haber = dinero(linea.haber, "haber")
            if linea.cuenta_id <= 0:
                raise ReglaNegocioError("Cada partida debe referenciar una cuenta válida.")
            if not linea.descripcion or len(linea.descripcion) > 255:
                raise ReglaNegocioError(
                    "Cada partida requiere una descripción de hasta 255 caracteres."
                )
            if debe < CERO or haber < CERO or (debe > CERO and haber > CERO):
                raise ReglaNegocioError(
                    "Una partida debe registrar debe o haber, no ambos ni importes negativos."
                )
            if debe == CERO and haber == CERO:
                raise ReglaNegocioError("Una partida no puede tener ambos importes en cero.")
            debe_total += debe
            haber_total += haber

        if debe_total <= CERO or debe_total != haber_total:
            raise ReglaNegocioError(
                f"El asiento no está balanceado: debe {debe_total:.2f}, haber {haber_total:.2f}."
            )
        return debe_total, haber_total

    @staticmethod
    def _cuenta_por_codigo(codigo, cache):
        if codigo not in cache:
            cuenta = PlanCuenta.objects.filter(codigo=codigo).first()
            if cuenta is None:
                raise ReglaNegocioError(f"No existe la cuenta contable con código {codigo}.")
            cache[codigo] = cuenta.pk
        return cache[codigo]

    @staticmethod
    def _repartir(total, partidas):
        total = dinero(total)
        peso_total = sum((peso for _, peso in partidas), CERO)
        if not partidas or peso_total <= CERO:
            raise ReglaNegocioError("No se puede distribuir un importe sin partidas con saldo.")

        repartido = CERO
        resultado = []
        for indice, (cuenta_id, peso) in enumerate(partidas):
            if indice == len(partidas) - 1:
                importe = total - repartido
            else:
                importe = dinero(total * peso / peso_total)
                repartido += importe
            if importe > CERO:
                resultado.append((cuenta_id, importe))
        return resultado

    @staticmethod
    def _siguiente_numero(fecha):
        if connection.vendor != "postgresql":
            raise ReglaNegocioError("La numeración de asientos requiere PostgreSQL.")

        prefijo = f"ASI-{fecha:%Y%m}-"
        with connection.cursor() as cursor:
            cursor.execute("SELECT pg_advisory_xact_lock(hashtext(%s))", [prefijo])

        mayor = 0
        numeros = AsientoContable.objects.filter(
            fecha__year=fecha.year,
            fecha__month=fecha.month,
            numero_asiento__startswith=prefijo,
        ).values_list("numero_asiento", flat=True)
        for numero in numeros:
            consecutivo = numero.removeprefix(prefijo)
            if consecutivo.isdigit():
                mayor = max(mayor, int(consecutivo))
        return f"{prefijo}{mayor + 1:05d}"

    @transaction.atomic
    def _crear_asiento(self, *, fecha, descripcion, usuario, lineas, sucursal=None):
        self.validar_partidas(lineas)
        if not descripcion or len(descripcion) > 255:
            raise ReglaNegocioError("El asiento requiere una descripción de hasta 255 caracteres.")
        if usuario is None:
            raise ReglaNegocioError("Se requiere el usuario responsable del asiento.")

        ids_cuenta = {linea.cuenta_id for linea in lineas}
        cuentas = PlanCuenta.objects.select_for_update().filter(pk__in=ids_cuenta).in_bulk()
        if ids_cuenta - cuentas.keys():
            raise ReglaNegocioError("Una o más cuentas del asiento no existen.")
        for cuenta in cuentas.values():
            if not cuenta.activa or not cuenta.acepta_movimientos:
                raise ReglaNegocioError(
                    f"La cuenta {cuenta.codigo} está inactiva o no acepta movimientos."
                )

        asiento = AsientoContable.objects.create(
            numero_asiento=self._siguiente_numero(fecha),
            fecha=fecha,
            tipo_asiento=TipoAsientoChoices.DIARIO,
            descripcion=descripcion,
            estado=EstadoAsientoChoices.PENDIENTE,
            usuario=usuario,
            sucursal=sucursal or usuario.sucursal,
        )
        DetalleAsiento.objects.bulk_create(
            [
                DetalleAsiento(
                    asiento=asiento,
                    cuenta_id=linea.cuenta_id,
                    debe=dinero(linea.debe),
                    haber=dinero(linea.haber),
                    descripcion=linea.descripcion,
                )
                for linea in lineas
            ]
        )
        asiento.estado = EstadoAsientoChoices.CONTABILIZADO
        asiento.save(update_fields=("estado",))
        return asiento

    @transaction.atomic
    def contabilizar_venta(self, venta, usuario: Usuario | None = None):
        venta = (
            Venta.objects.select_for_update(of=("self",))
            .select_related("cliente", "usuario")
            .get(pk=venta.pk)
        )
        if venta.estado_contable != EstadoContableChoices.NO_CONTABILIZADO or venta.asiento_id:
            raise ReglaNegocioError("La venta ya fue contabilizada o no está pendiente.")

        detalles = list(
            DetalleVenta.objects.select_for_update(of=("self",))
            .filter(venta=venta)
            .select_related("producto__categoria", "lote")
            .order_by("pk")
        )
        if not detalles:
            raise ReglaNegocioError("No se puede contabilizar una venta sin detalles.")

        subtotal_calculado = CERO
        descuento_calculado = CERO
        costo_por_cuenta = defaultdict(lambda: CERO)
        inventario_por_cuenta = defaultdict(lambda: CERO)
        pesos_ingreso = []
        cache_cuentas = {}

        for detalle in detalles:
            if detalle.lote_id is None or detalle.lote.producto_id != detalle.producto_id:
                raise ReglaNegocioError(
                    "Cada detalle vendido debe estar asociado a un lote del producto."
                )
            if detalle.cantidad <= 0:
                raise ReglaNegocioError("La cantidad de cada detalle vendido debe ser positiva.")

            precio = dinero(detalle.precio_unitario, "precio unitario")
            descuento = dinero(detalle.descuento_unitario, "descuento unitario")
            if precio < CERO or descuento < CERO or descuento > precio:
                raise ReglaNegocioError("El precio o descuento de un detalle de venta no es válido.")

            base_linea = dinero(detalle.cantidad * (precio - descuento))
            subtotal_calculado += base_linea
            descuento_calculado += dinero(detalle.cantidad * descuento)
            categoria = detalle.producto.categoria
            cuenta_ingreso = categoria.cuenta_ingreso_id or self._cuenta_por_codigo(
                self.CUENTA_INGRESO_VENTAS, cache_cuentas
            )
            pesos_ingreso.append((cuenta_ingreso, base_linea))

            costo_unitario = (
                detalle.costo_unitario
                if detalle.costo_unitario is not None
                else detalle.lote.costo_unitario
            )
            costo_unitario = dinero(costo_unitario, "costo unitario")
            if costo_unitario < CERO:
                raise ReglaNegocioError("El costo unitario de una venta no puede ser negativo.")
            costo_linea = dinero(detalle.cantidad * costo_unitario)
            if costo_linea:
                cuenta_costo = categoria.cuenta_costo_venta_id or self._cuenta_por_codigo(
                    self.CUENTA_COSTO_VENTAS, cache_cuentas
                )
                cuenta_inventario = categoria.cuenta_inventario_id or self._cuenta_por_codigo(
                    self.CUENTA_INVENTARIO, cache_cuentas
                )
                costo_por_cuenta[cuenta_costo] += costo_linea
                inventario_por_cuenta[cuenta_inventario] += costo_linea

        subtotal = dinero(venta.subtotal, "subtotal de venta")
        descuento_total = dinero(venta.descuento, "descuento de venta")
        if dinero(subtotal_calculado) != subtotal or dinero(descuento_calculado) != descuento_total:
            raise ReglaNegocioError("Los totales de venta no coinciden con sus detalles.")

        impuestos = self.calcular_impuestos_venta(subtotal)
        if (
            dinero(venta.iva, "IVA de venta") != impuestos.iva
            or dinero(venta.it, "IT de venta") != impuestos.it
        ):
            raise ReglaNegocioError(
                "Los impuestos guardados no coinciden con el cálculo del negocio."
            )

        lineas = []
        cuenta_caja = self._cuenta_por_codigo(self.CUENTA_CAJA, cache_cuentas)
        lineas.append(LineaAsiento(cuenta_caja, impuestos.total, CERO, "Cobro de venta"))
        for cuenta_id, importe in self._repartir(
            dinero(subtotal + impuestos.it),
            pesos_ingreso,
        ):
            lineas.append(LineaAsiento(cuenta_id, CERO, importe, "Ingreso por venta"))

        if impuestos.iva:
            cuenta_iva = self._cuenta_por_codigo(self.CUENTA_DEBITO_FISCAL_IVA, cache_cuentas)
            lineas.append(LineaAsiento(cuenta_iva, CERO, impuestos.iva, "Débito fiscal IVA"))
        if impuestos.it:
            cuenta_gasto_it = self._cuenta_por_codigo(self.CUENTA_GASTO_IT, cache_cuentas)
            cuenta_it = self._cuenta_por_codigo(self.CUENTA_IT_POR_PAGAR, cache_cuentas)
            lineas.append(LineaAsiento(cuenta_gasto_it, impuestos.it, CERO, "Gasto por IT"))
            lineas.append(LineaAsiento(cuenta_it, CERO, impuestos.it, "IT por pagar"))
        for cuenta_id, importe in costo_por_cuenta.items():
            lineas.append(LineaAsiento(cuenta_id, importe, CERO, "Costo de mercadería vendida"))
        for cuenta_id, importe in inventario_por_cuenta.items():
            lineas.append(LineaAsiento(cuenta_id, CERO, importe, "Salida de inventario"))

        descripcion = f"Venta {venta.pk}"
        if venta.cliente_id:
            descripcion += f" - {venta.cliente.nombre}"
        asiento = self._crear_asiento(
            fecha=timezone.localtime(venta.fecha_hora).date(),
            descripcion=descripcion,
            usuario=usuario or venta.usuario,
            lineas=lineas,
            sucursal=venta.sucursal,
        )
        venta.asiento = asiento
        venta.estado_contable = EstadoContableChoices.CONTABILIZADO
        venta.save(update_fields=("asiento", "estado_contable"))
        return asiento

    @transaction.atomic
    def contabilizar_compra(self, compra, usuario: Usuario | None = None):
        compra = (
            Compra.objects.select_for_update()
            .select_related("proveedor", "usuario")
            .get(pk=compra.pk)
        )
        if compra.estado != EstadoCompraChoices.RECIBIDA:
            raise ReglaNegocioError("Solo se pueden contabilizar compras recibidas.")
        if compra.estado_contable != EstadoContableChoices.NO_CONTABILIZADO or compra.asiento_id:
            raise ReglaNegocioError("La compra ya fue contabilizada.")

        detalles = list(
            DetalleCompra.objects.select_for_update()
            .filter(compra=compra)
            .select_related("producto__categoria")
            .order_by("pk")
        )
        if not detalles:
            raise ReglaNegocioError("No se puede contabilizar una compra sin detalles.")

        inventario_por_cuenta = defaultdict(lambda: CERO)
        cache_cuentas = {}
        subtotal_calculado = CERO
        for detalle in detalles:
            if detalle.cantidad <= 0:
                raise ReglaNegocioError("La cantidad de cada detalle de compra debe ser positiva.")
            costo = dinero(detalle.costo_unitario, "costo unitario")
            if costo < CERO:
                raise ReglaNegocioError("El costo unitario no puede ser negativo.")
            importe = dinero(detalle.cantidad * costo)
            subtotal_calculado += importe
            if importe:
                cuenta = detalle.producto.categoria.cuenta_inventario_id or self._cuenta_por_codigo(
                    self.CUENTA_INVENTARIO, cache_cuentas
                )
                inventario_por_cuenta[cuenta] += importe

        subtotal = dinero(compra.subtotal, "subtotal de compra")
        impuestos = dinero(compra.impuestos, "impuestos de compra")
        if subtotal <= CERO or dinero(subtotal_calculado) != subtotal:
            raise ReglaNegocioError("El subtotal de compra no coincide con sus detalles.")
        if impuestos < CERO:
            raise ReglaNegocioError("Los impuestos de compra no pueden ser negativos.")

        lineas = [
            LineaAsiento(cuenta_id, importe, CERO, "Ingreso de mercadería")
            for cuenta_id, importe in inventario_por_cuenta.items()
        ]
        if impuestos:
            cuenta_iva = self._cuenta_por_codigo(self.CUENTA_CREDITO_FISCAL_IVA, cache_cuentas)
            lineas.append(LineaAsiento(cuenta_iva, impuestos, CERO, "Crédito fiscal IVA"))
        cuenta_proveedores = self._cuenta_por_codigo(self.CUENTA_PROVEEDORES, cache_cuentas)
        lineas.append(
            LineaAsiento(
                cuenta_proveedores,
                CERO,
                dinero(subtotal + impuestos),
                f"Cuenta por pagar a proveedor {compra.proveedor.nombre}",
            )
        )

        asiento = self._crear_asiento(
            fecha=compra.fecha_compra,
            descripcion=f"Compra {compra.numero_compra or compra.pk} - {compra.proveedor.nombre}",
            usuario=usuario or compra.usuario,
            lineas=lineas,
            sucursal=compra.sucursal,
        )
        compra.asiento = asiento
        compra.estado_contable = EstadoContableChoices.CONTABILIZADO
        compra.save(update_fields=("asiento", "estado_contable"))
        return asiento

    @transaction.atomic
    def contabilizar_gasto(self, gasto, usuario: Usuario | None = None):
        gasto = (
            GastoOperativo.objects.select_for_update(of=("self",))
            .select_related("categoria_gasto__cuenta", "usuario")
            .get(pk=gasto.pk)
        )
        if gasto.estado != EstadoGastoChoices.PAGADO:
            raise ReglaNegocioError("Solo se pueden contabilizar gastos pagados.")
        if gasto.estado_contable != EstadoContableChoices.NO_CONTABILIZADO or gasto.asiento_id:
            raise ReglaNegocioError("El gasto ya fue contabilizado.")

        monto = dinero(gasto.monto, "monto del gasto")
        cuenta_gasto = gasto.categoria_gasto.cuenta
        if monto <= CERO:
            raise ReglaNegocioError("El monto del gasto debe ser mayor que cero.")
        if cuenta_gasto is None:
            raise ReglaNegocioError("La categoría del gasto debe tener una cuenta contable asignada.")

        cache_cuentas = {}
        cuenta_caja = self._cuenta_por_codigo(self.CUENTA_CAJA, cache_cuentas)
        asiento = self._crear_asiento(
            fecha=gasto.fecha_gasto,
            descripcion=f"Gasto operativo {gasto.numero_gasto}",
            usuario=usuario or gasto.usuario,
            lineas=[
                LineaAsiento(cuenta_gasto.pk, monto, CERO, gasto.descripcion),
                LineaAsiento(cuenta_caja, CERO, monto, "Pago de gasto operativo"),
            ],
            sucursal=gasto.sucursal,
        )
        gasto.asiento = asiento
        gasto.estado_contable = EstadoContableChoices.CONTABILIZADO
        gasto.save(update_fields=("asiento", "estado_contable"))
        return asiento
