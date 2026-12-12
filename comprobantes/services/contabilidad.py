from collections import defaultdict
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

from django.db import transaction
from django.utils import timezone

from core.exceptions import ReglaNegocioError
from cuentas.models import PlanCuenta

from ..models import (
    AsientoContable,
    DetalleAsiento,
    EstadoAsientoChoices,
    EstadoCompraChoices,
    EstadoContableChoices,
    EstadoGastoChoices,
    TipoAsientoChoices,
    TipoPagoChoices,
)

CENTAVO = Decimal("0.01")
MAXIMO_IMPORTE = Decimal("1000000000000.00")
IVA = Decimal("0.13")
IT = Decimal("0.03")


def dinero(valor, campo="importe"):
    try:
        resultado = Decimal(str(valor)).quantize(CENTAVO, rounding=ROUND_HALF_UP)
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise ReglaNegocioError(f"El campo {campo} debe ser un importe válido.") from exc
    if not resultado.is_finite():
        raise ReglaNegocioError(f"El campo {campo} debe ser un importe válido.")
    if abs(resultado) >= MAXIMO_IMPORTE:
        raise ReglaNegocioError(f"El campo {campo} excede el máximo permitido.")
    return resultado


class ContabilidadService:
    CUENTA_CAJA = "1.1.1.01"
    CUENTA_INVENTARIO = "1.1.3.02"
    CUENTA_CREDITO_FISCAL_IVA = "1.1.2.06"
    CUENTA_DEBITO_FISCAL_IVA = "2.1.8"
    CUENTA_IT_POR_PAGAR = "2.1.7.04"
    CUENTA_COSTO_VENTAS = "6.1"
    CUENTA_INGRESO_VENTAS = "5.1.1.01"
    CUENTA_PROVEEDORES = "2.1.1"

    @staticmethod
    def calcular_impuestos_venta(subtotal):
        subtotal = dinero(subtotal, "subtotal")
        if subtotal <= 0:
            raise ReglaNegocioError("El subtotal debe ser mayor que cero.")
        iva = dinero(subtotal * IVA, "IVA")
        total = dinero((subtotal + iva) / (Decimal("1.00") - IT), "total")
        it = total - subtotal - iva
        return subtotal, iva, it, total

    @staticmethod
    def validar_partidas(lineas):
        if len(lineas) < 2:
            raise ReglaNegocioError("Un asiento debe tener al menos dos partidas.")
        debe = Decimal("0.00")
        haber = Decimal("0.00")
        for linea in lineas:
            valor_debe = dinero(linea["debe"], "debe")
            valor_haber = dinero(linea["haber"], "haber")
            if valor_debe < 0 or valor_haber < 0:
                raise ReglaNegocioError("Los importes del asiento no pueden ser negativos.")
            if (valor_debe > 0) == (valor_haber > 0):
                raise ReglaNegocioError("Cada partida debe tener debe o haber, pero no ambos.")
            if not linea.get("descripcion") or len(linea["descripcion"]) > 255:
                raise ReglaNegocioError(
                    "Cada partida requiere una descripción de hasta 255 caracteres."
                )
            debe += valor_debe
            haber += valor_haber
        if debe == 0 or debe != haber:
            raise ReglaNegocioError(
                f"El asiento no está balanceado: debe {debe:.2f}, haber {haber:.2f}."
            )
        return debe, haber

    @staticmethod
    def _cuenta_por_codigo(codigo):
        cuenta = PlanCuenta.objects.filter(codigo=codigo).first()
        if cuenta is None:
            raise ReglaNegocioError(f"No existe la cuenta contable {codigo}.")
        return cuenta

    @staticmethod
    def _cuenta_valida(cuenta_id):
        try:
            cuenta = PlanCuenta.objects.get(pk=cuenta_id)
        except PlanCuenta.DoesNotExist as exc:
            raise ReglaNegocioError("Una cuenta del asiento no existe.") from exc
        if not cuenta.activa or not cuenta.acepta_movimientos:
            raise ReglaNegocioError(
                f"La cuenta {cuenta.codigo} está inactiva o no acepta movimientos."
            )
        return cuenta

    @staticmethod
    def _numero_asiento(fecha):
        if PlanCuenta.objects.select_for_update().order_by("pk").first() is None:
            raise ReglaNegocioError("No hay cuentas contables para generar asientos.")
        prefijo = f"ASI-{fecha:%Y%m}-"
        numeros = (
            AsientoContable.objects.select_for_update()
            .filter(numero_asiento__startswith=prefijo)
            .values_list("numero_asiento", flat=True)
        )
        mayor = 0
        for numero in numeros:
            consecutivo = numero.removeprefix(prefijo)
            if consecutivo.isdigit():
                mayor = max(mayor, int(consecutivo))
        return f"{prefijo}{mayor + 1:05d}"

    @transaction.atomic
    def crear_asiento(
        self,
        *,
        fecha,
        descripcion,
        usuario,
        lineas,
        origen=None,
        origen_id=None,
        contabilizado=True,
        tipo=TipoAsientoChoices.DIARIO,
    ):
        if not descripcion or len(descripcion) > 255:
            raise ReglaNegocioError("El asiento requiere una descripción de hasta 255 caracteres.")
        if not usuario:
            raise ReglaNegocioError("Se requiere el usuario responsable.")
        if tipo not in TipoAsientoChoices.values:
            raise ReglaNegocioError("El tipo de asiento no es válido.")
        if len(lineas) < 2:
            raise ReglaNegocioError("Un asiento debe tener al menos dos partidas.")
        for linea in lineas:
            debe = dinero(linea["debe"], "debe")
            haber = dinero(linea["haber"], "haber")
            if debe < 0 or haber < 0 or (debe > 0) == (haber > 0):
                raise ReglaNegocioError("Cada partida debe tener un único importe no negativo.")
            if not linea.get("descripcion") or len(linea["descripcion"]) > 255:
                raise ReglaNegocioError(
                    "Cada partida requiere una descripción de hasta 255 caracteres."
                )
        cuentas = [self._cuenta_valida(linea["cuenta_id"]) for linea in lineas]
        if contabilizado:
            self.validar_partidas(lineas)
        asiento = AsientoContable.objects.create(
            numero_asiento=self._numero_asiento(fecha),
            fecha=fecha,
            tipo_asiento=tipo,
            descripcion=descripcion,
            origen=origen,
            origen_id=origen_id,
            estado=(
                EstadoAsientoChoices.CONTABILIZADO
                if contabilizado
                else EstadoAsientoChoices.PENDIENTE
            ),
            usuario=usuario,
        )
        DetalleAsiento.objects.bulk_create(
            [
                DetalleAsiento(
                    asiento=asiento,
                    cuenta=cuenta,
                    debe=dinero(linea["debe"], "debe"),
                    haber=dinero(linea["haber"], "haber"),
                    descripcion=linea["descripcion"],
                )
                for cuenta, linea in zip(cuentas, lineas, strict=True)
            ]
        )
        return asiento

    @transaction.atomic
    def contabilizar_asiento(self, asiento_id):
        asiento = AsientoContable.objects.select_for_update().get(pk=asiento_id)
        if asiento.estado != EstadoAsientoChoices.PENDIENTE:
            raise ReglaNegocioError("Solo se pueden contabilizar asientos pendientes.")
        detalles = list(asiento.detalles.select_related("cuenta").order_by("pk"))
        lineas = [
            {
                "debe": detalle.debe,
                "haber": detalle.haber,
                "descripcion": detalle.descripcion,
            }
            for detalle in detalles
        ]
        self.validar_partidas(lineas)
        for detalle in detalles:
            if not detalle.cuenta.activa or not detalle.cuenta.acepta_movimientos:
                raise ReglaNegocioError(
                    f"La cuenta {detalle.cuenta.codigo} está inactiva o no acepta movimientos."
                )
        asiento.estado = EstadoAsientoChoices.CONTABILIZADO
        asiento.save(update_fields=("estado", "modificado"))
        return asiento

    @transaction.atomic
    def contabilizar_venta(self, venta, usuario=None):
        if venta.asiento_id:
            raise ReglaNegocioError("La venta ya tiene un asiento contable.")
        if venta.estado_contable != EstadoContableChoices.NO_CONTABILIZADO:
            raise ReglaNegocioError("Solo se pueden contabilizar ventas no contabilizadas.")
        subtotal, iva, it, total = self.calcular_impuestos_venta(venta.subtotal)
        if dinero(venta.iva) != iva or dinero(venta.it) != it or dinero(venta.total) != total:
            raise ReglaNegocioError("Los importes de venta no coinciden con el cálculo contable.")
        detalles = list(
            venta.detalles.select_related(
                "producto__cuenta_costo_venta",
                "producto__cuenta_inventario",
                "producto__cuenta_ingreso",
            )
        )
        if dinero(sum((detalle.subtotal for detalle in detalles), Decimal("0.00"))) != subtotal:
            raise ReglaNegocioError("El subtotal de venta no coincide con sus detalles.")

        codigo_cuenta_pago = (
            self.CUENTA_CAJA if venta.tipo_pago == TipoPagoChoices.EFECTIVO else "1.1.1.04"
        )
        caja = self._cuenta_por_codigo(codigo_cuenta_pago)
        cuenta_iva = self._cuenta_por_codigo(self.CUENTA_DEBITO_FISCAL_IVA)
        cuenta_it = self._cuenta_por_codigo(self.CUENTA_IT_POR_PAGAR)
        ingresos_por_cuenta = defaultdict(lambda: Decimal("0.00"))
        costo_por_cuenta = defaultdict(lambda: Decimal("0.00"))
        inventario_por_cuenta = defaultdict(lambda: Decimal("0.00"))
        for detalle in detalles:
            cuenta_ingreso = detalle.producto.cuenta_ingreso or self._cuenta_por_codigo(
                self.CUENTA_INGRESO_VENTAS
            )
            ingresos_por_cuenta[cuenta_ingreso.pk] += dinero(detalle.subtotal, "detalle de venta")
            costo = dinero(detalle.cantidad * detalle.costo_unitario, "costo de venta")
            if costo:
                cuenta_costo = detalle.producto.cuenta_costo_venta or self._cuenta_por_codigo(
                    self.CUENTA_COSTO_VENTAS
                )
                cuenta_inv = detalle.producto.cuenta_inventario or self._cuenta_por_codigo(
                    self.CUENTA_INVENTARIO
                )
                costo_por_cuenta[cuenta_costo.pk] += costo
                inventario_por_cuenta[cuenta_inv.pk] += costo

        lineas = [
            {
                "cuenta_id": caja.pk,
                "debe": total,
                "haber": 0,
                "descripcion": "Cobro de venta",
            },
            {
                "cuenta_id": cuenta_iva.pk,
                "debe": 0,
                "haber": iva,
                "descripcion": "Débito fiscal IVA",
            }
            if iva
            else None,
            {
                "cuenta_id": cuenta_it.pk,
                "debe": 0,
                "haber": it,
                "descripcion": "IT por pagar",
            }
            if it
            else None,
        ]
        lineas = [linea for linea in lineas if linea is not None]
        lineas.extend(
            {
                "cuenta_id": cuenta_id,
                "debe": 0,
                "haber": monto,
                "descripcion": "Ingreso por venta",
            }
            for cuenta_id, monto in ingresos_por_cuenta.items()
            if monto
        )
        lineas.extend(
            {
                "cuenta_id": cuenta_id,
                "debe": monto,
                "haber": 0,
                "descripcion": "Costo de mercadería vendida",
            }
            for cuenta_id, monto in costo_por_cuenta.items()
        )
        lineas.extend(
            {
                "cuenta_id": cuenta_id,
                "debe": 0,
                "haber": monto,
                "descripcion": "Salida de inventario",
            }
            for cuenta_id, monto in inventario_por_cuenta.items()
        )
        asiento = self.crear_asiento(
            fecha=timezone.localtime(venta.fecha_hora).date(),
            descripcion=f"Venta {venta.pk}",
            usuario=usuario or venta.usuario,
            lineas=lineas,
            origen="venta",
            origen_id=venta.pk,
        )
        venta.asiento = asiento
        venta.estado_contable = EstadoContableChoices.CONTABILIZADO
        venta.save(update_fields=("asiento", "estado_contable", "modificado"))
        return asiento

    @transaction.atomic
    def contabilizar_compra(self, compra, usuario=None):
        if compra.asiento_id:
            raise ReglaNegocioError("La compra ya tiene un asiento contable.")
        if compra.estado != EstadoCompraChoices.RECIBIDA:
            raise ReglaNegocioError("Solo se pueden contabilizar compras recibidas.")
        inventario_por_cuenta = defaultdict(lambda: Decimal("0.00"))
        for detalle in compra.detalles.select_related("producto__cuenta_inventario"):
            cuenta = detalle.producto.cuenta_inventario or self._cuenta_por_codigo(
                self.CUENTA_INVENTARIO
            )
            inventario_por_cuenta[cuenta.pk] += dinero(detalle.subtotal, "subtotal de compra")
        credito_fiscal = dinero(compra.credito_fiscal, "crédito fiscal")
        total = dinero(compra.total, "total de compra")
        subtotal = sum(inventario_por_cuenta.values(), Decimal("0.00"))
        if dinero(subtotal + credito_fiscal) != total:
            raise ReglaNegocioError("El total de compra no coincide con sus partidas contables.")
        cuenta_iva = self._cuenta_por_codigo(self.CUENTA_CREDITO_FISCAL_IVA)
        cuenta_proveedores = self._cuenta_por_codigo(self.CUENTA_PROVEEDORES)
        lineas = [
            {
                "cuenta_id": cuenta_id,
                "debe": importe,
                "haber": 0,
                "descripcion": "Ingreso de mercadería",
            }
            for cuenta_id, importe in inventario_por_cuenta.items()
            if importe
        ]
        if credito_fiscal:
            lineas.append(
                {
                    "cuenta_id": cuenta_iva.pk,
                    "debe": credito_fiscal,
                    "haber": 0,
                    "descripcion": "Crédito fiscal IVA",
                }
            )
        lineas.append(
            {
                "cuenta_id": cuenta_proveedores.pk,
                "debe": 0,
                "haber": total,
                "descripcion": f"Cuenta por pagar a {compra.proveedor.nombre}",
            }
        )
        asiento = self.crear_asiento(
            fecha=compra.fecha,
            descripcion=f"Compra {compra.numero_compra or compra.pk}",
            usuario=usuario or compra.usuario,
            lineas=lineas,
            origen="compra",
            origen_id=compra.pk,
        )
        compra.asiento = asiento
        compra.estado_contable = EstadoContableChoices.CONTABILIZADO
        compra.save(update_fields=("asiento", "estado_contable", "modificado"))
        return asiento

    @transaction.atomic
    def contabilizar_gasto(self, gasto, usuario=None):
        if gasto.asiento_id:
            raise ReglaNegocioError("El gasto ya tiene un asiento contable.")
        if gasto.estado != EstadoGastoChoices.PAGADO:
            raise ReglaNegocioError("Solo se pueden contabilizar gastos pagados.")
        caja = self._cuenta_por_codigo(self.CUENTA_CAJA)
        asiento = self.crear_asiento(
            fecha=gasto.fecha_gasto,
            descripcion=f"Gasto operativo {gasto.numero_gasto}",
            usuario=usuario or gasto.usuario,
            origen="gasto",
            origen_id=gasto.pk,
            lineas=[
                {
                    "cuenta_id": gasto.cuenta_id,
                    "debe": gasto.monto,
                    "haber": 0,
                    "descripcion": gasto.descripcion,
                },
                {
                    "cuenta_id": caja.pk,
                    "debe": 0,
                    "haber": gasto.monto,
                    "descripcion": "Pago de gasto operativo",
                },
            ],
        )
        gasto.asiento = asiento
        gasto.estado_contable = EstadoContableChoices.CONTABILIZADO
        gasto.save(update_fields=("asiento", "estado_contable", "modificado"))
        return asiento
