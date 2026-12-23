from collections import defaultdict
from datetime import date
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

from django.db import transaction
from django.db.models import F, Q, Sum
from django.utils import timezone

from cartera.models import Cliente, EstadoCarteraChoices, Proveedor, TipoCarteraChoices
from cartera.services import (
    ErrorValidacionCartera,
    anular_cuenta_cartera,
    crear_cuenta_cartera,
)
from comprobantes.models import EstadoComprobanteChoices, TipoComprobanteChoices
from comprobantes.services import (
    ErrorValidacionComprobante,
    anular_comprobante,
    crear_comprobante,
)
from cuentas.models import PlanCuenta

from .models import (
    Compra,
    CondicionPagoChoices,
    DetalleCompra,
    DetalleVenta,
    EstadoCompraChoices,
    EstadoLoteChoices,
    EstadoVentaChoices,
    LoteInventario,
    MetodoPagoCompraChoices,
    MetodoPagoVentaChoices,
    MovimientoInventario,
    Producto,
    TipoMovimientoInventarioChoices,
    Venta,
)

CERO = Decimal("0.00")
CIEN = Decimal("100.00")
MAX_IMPORTE = Decimal("999999999999.99")
TASA_IVA = Decimal("0.13")
TASA_NETO = Decimal("0.87")
TASA_IT = Decimal("0.03")

CUENTA_CAJA = "1.1.1.01"
CUENTA_BANCO = "1.1.1.04"
CUENTA_CXC = "1.1.2.01"
CUENTA_CREDITO_FISCAL_IVA = "1.1.2.06"
CUENTA_INVENTARIO = "1.1.3.04"
CUENTA_CXP = "2.1.1"
CUENTA_IT_POR_PAGAR = "2.1.7.04"
CUENTA_DEBITO_FISCAL_IVA = "2.1.8"
CUENTA_VENTAS = "5.1.1.01"
CUENTA_CMV = "6.1"
CUENTA_GASTO_IT = "6.4.2.01"
CUENTA_MERMA = "6.5.1"


class ErrorValidacionOperacion(Exception):
    """Error de negocio o validación para Inventario, Compras y Punto de Venta."""

    def __init__(self, errores=None, mensaje="Revisa los datos ingresados.", status=422):
        super().__init__(mensaje)
        self.errores = errores or {}
        self.mensaje = mensaje
        self.status = status


def _q2(valor: Decimal) -> Decimal:
    return valor.quantize(CERO, rounding=ROUND_HALF_UP)


def _parsear_bool(valor, defecto=False) -> bool:
    if isinstance(valor, bool):
        return valor
    if valor is None:
        return defecto
    if isinstance(valor, (int, float)):
        return bool(valor)
    texto = str(valor).strip().lower()
    if texto in ("true", "1", "si", "sí", "on"):
        return True
    if texto in ("false", "0", "no", "off", ""):
        return False
    return defecto


def _parsear_fecha(valor, campo: str, obligatorio=True) -> tuple[date | None, str | None]:
    if isinstance(valor, date):
        return valor, None
    texto = str(valor or "").strip()
    if not texto:
        if obligatorio:
            return None, f"La fecha de {campo} es obligatoria (YYYY-MM-DD)."
        return None, None
    try:
        fecha = date.fromisoformat(texto)
    except ValueError:
        return None, f"Ingresa una fecha válida (YYYY-MM-DD) para {campo}."
    if fecha.isoformat() != texto:
        return None, f"Ingresa una fecha válida (YYYY-MM-DD) para {campo}."
    return fecha, None


def _parsear_decimal(
    valor,
    campo: str,
    *,
    permitir_cero=False,
    max_decimales=2,
) -> tuple[Decimal | None, str | None]:
    if isinstance(valor, bool):
        return None, f"El campo {campo} debe ser numérico."
    if valor is None or str(valor).strip() == "":
        return None, f"Ingresa un valor numérico para {campo}."
    try:
        texto = str(valor).strip().replace(",", "")
        numero = Decimal(texto)
    except (InvalidOperation, ValueError):
        return None, f"El campo {campo} no tiene un formato numérico válido."
    if not numero.is_finite():
        return None, f"El campo {campo} debe ser un número finito."
    if numero < CERO:
        return None, f"El campo {campo} no puede ser negativo."
    if not permitir_cero and numero == CERO:
        return None, f"El campo {campo} debe ser mayor a cero."
    if numero > MAX_IMPORTE:
        return None, f"El campo {campo} supera el límite permitido."
    exponente = numero.as_tuple().exponent
    if isinstance(exponente, int) and exponente < -max_decimales:
        return None, f"El campo {campo} admite como máximo {max_decimales} decimales."
    return _q2(numero), None


def _parsear_entero_positivo(valor) -> int | None:
    if isinstance(valor, bool) or valor in (None, ""):
        return None
    try:
        numero = int(valor)
    except (TypeError, ValueError):
        return None
    return numero if numero > 0 else None


def _obtener_cuenta(codigo: str) -> PlanCuenta:
    cuenta = PlanCuenta.objects.filter(
        codigo=codigo,
        activa=True,
        acepta_movimientos=True,
    ).first()
    if cuenta is None:
        raise ErrorValidacionOperacion(
            {
                "cuenta": [
                    f"La cuenta contable {codigo} no existe, está inactiva o no acepta movimientos."
                ]
            },
            f"Falta la cuenta contable {codigo} en el Plan de Cuentas.",
            status=422,
        )
    return cuenta


def _cuenta_inventario_producto(producto: Producto) -> PlanCuenta:
    if (
        producto.cuenta_inventario
        and producto.cuenta_inventario.activa
        and producto.cuenta_inventario.acepta_movimientos
    ):
        return producto.cuenta_inventario
    return _obtener_cuenta(CUENTA_INVENTARIO)


def _cuenta_costo_venta_producto(producto: Producto) -> PlanCuenta:
    if (
        producto.cuenta_costo_venta
        and producto.cuenta_costo_venta.activa
        and producto.cuenta_costo_venta.acepta_movimientos
    ):
        return producto.cuenta_costo_venta
    return _obtener_cuenta(CUENTA_CMV)


def _cuenta_ingreso_producto(producto: Producto) -> PlanCuenta:
    if (
        producto.cuenta_ingreso
        and producto.cuenta_ingreso.activa
        and producto.cuenta_ingreso.acepta_movimientos
    ):
        return producto.cuenta_ingreso
    return _obtener_cuenta(CUENTA_VENTAS)


def _cuenta_pago_contado(metodo_pago: str) -> PlanCuenta:
    if metodo_pago == MetodoPagoVentaChoices.EFECTIVO:
        return _obtener_cuenta(CUENTA_CAJA)
    return _obtener_cuenta(CUENTA_BANCO)


def _siguiente_numero_compra(gestion: int) -> tuple[int, str]:
    ultimo = (
        Compra.objects.select_for_update().filter(gestion=gestion).order_by("-correlativo").first()
    )
    correlativo = (ultimo.correlativo + 1) if ultimo else 1
    return correlativo, f"COMP-{gestion}-{correlativo:05d}"


def _siguiente_numero_venta(gestion: int) -> tuple[int, str]:
    ultimo = (
        Venta.objects.select_for_update().filter(gestion=gestion).order_by("-correlativo").first()
    )
    correlativo = (ultimo.correlativo + 1) if ultimo else 1
    return correlativo, f"VTA-{gestion}-{correlativo:05d}"


def _siguiente_numero_lote(fecha_ingreso: date) -> str:
    prefijo = f"LOT-{fecha_ingreso.strftime('%Y%m%d')}-"
    ultimo = (
        LoteInventario.objects.select_for_update()
        .filter(numero_lote__startswith=prefijo)
        .order_by("-numero_lote")
        .first()
    )
    correlativo = 1
    if ultimo:
        sufijo = ultimo.numero_lote.replace(prefijo, "")
        if sufijo.isdigit():
            correlativo = int(sufijo) + 1
    return f"{prefijo}{correlativo:05d}"


def _reconciliar_cubetas(
    cubetas: dict[int, Decimal], total_objetivo: Decimal
) -> dict[int, Decimal]:
    """Ajusta el redondeo de ±0.01 en la última cuenta para garantizar cuadre contable exacto."""
    if not cubetas:
        return {}
    suma_actual = sum(cubetas.values(), CERO)
    diferencia = _q2(total_objetivo - suma_actual)
    if diferencia != CERO:
        ultima_clave = list(cubetas.keys())[-1]
        cubetas[ultima_clave] = _q2(cubetas[ultima_clave] + diferencia)
    return {k: v for k, v in cubetas.items() if v > CERO}


def _crear_comprobante_operacion(datos: dict, usuario):
    try:
        return crear_comprobante(datos, usuario)
    except ErrorValidacionComprobante as exc:
        raise ErrorValidacionOperacion(
            exc.errores,
            exc.mensaje,
            status=exc.status,
        ) from exc


def _crear_cartera_operacion(datos: dict, usuario):
    try:
        return crear_cuenta_cartera(datos, usuario)
    except ErrorValidacionCartera as exc:
        raise ErrorValidacionOperacion(
            exc.errores,
            exc.mensaje,
            status=422,
        ) from exc


# ==================== INVENTARIO Y PEPS ====================


def stock_disponible_producto(producto: Producto, fecha_referencia: date | None = None) -> Decimal:
    """Devuelve el stock vendible (lotes activos, con saldo y no vencidos)."""
    fecha_ref = fecha_referencia or timezone.localdate()
    total = (
        LoteInventario.objects.filter(
            producto=producto,
            estado=EstadoLoteChoices.ACTIVO,
            cantidad_actual__gt=CERO,
        )
        .filter(Q(fecha_caducidad__isnull=True) | Q(fecha_caducidad__gte=fecha_ref))
        .aggregate(total=Sum("cantidad_actual"))["total"]
    )
    return _q2(total or CERO)


def valor_inventario_producto(producto: Producto, fecha_referencia: date | None = None) -> Decimal:
    """Valoriza el stock disponible real sumando cantidad_actual * costo_unitario de cada lote."""
    fecha_ref = fecha_referencia or timezone.localdate()
    lotes = LoteInventario.objects.filter(
        producto=producto,
        estado=EstadoLoteChoices.ACTIVO,
        cantidad_actual__gt=CERO,
    ).filter(Q(fecha_caducidad__isnull=True) | Q(fecha_caducidad__gte=fecha_ref))
    total = sum((_q2(lote.cantidad_actual * lote.costo_unitario) for lote in lotes), CERO)
    return _q2(total)


def _registrar_movimiento(
    *,
    lote: LoteInventario,
    tipo: str,
    cantidad: Decimal,
    costo_unitario: Decimal,
    fecha: date,
    usuario,
    referencia: str = "",
    observacion: str = "",
) -> MovimientoInventario:
    cantidad_q = _q2(cantidad)
    costo_u_q = _q2(costo_unitario)
    return MovimientoInventario.objects.create(
        lote=lote,
        producto=lote.producto,
        tipo=tipo,
        cantidad=cantidad_q,
        saldo_lote=_q2(lote.cantidad_actual),
        costo_unitario=costo_u_q,
        costo_total=_q2(cantidad_q * costo_u_q),
        fecha=fecha,
        referencia=referencia[:80],
        observacion=observacion[:255],
        usuario=usuario,
    )


@transaction.atomic
def ingresar_lote(
    *,
    producto: Producto,
    cantidad: Decimal,
    costo_unitario_neto: Decimal,
    fecha_ingreso: date,
    usuario,
    compra: Compra | None = None,
    proveedor: Proveedor | None = None,
    fecha_caducidad: date | None = None,
    referencia: str = "",
    observacion: str = "",
) -> LoteInventario:
    """Crea un lote de inventario y su entrada correspondiente en el Kardex."""
    if cantidad <= CERO:
        raise ErrorValidacionOperacion(
            {"cantidad": ["La cantidad a ingresar debe ser mayor a cero."]},
            "Cantidad inválida.",
        )
    if costo_unitario_neto < CERO:
        raise ErrorValidacionOperacion(
            {"costo_unitario": ["El costo unitario no puede ser negativo."]},
            "Costo unitario inválido.",
        )
    if fecha_caducidad and fecha_caducidad < fecha_ingreso:
        raise ErrorValidacionOperacion(
            {"fecha_caducidad": ["La fecha de caducidad no puede ser anterior al ingreso."]},
            "Fecha de caducidad inválida.",
        )

    numero_lote = _siguiente_numero_lote(fecha_ingreso)
    lote = LoteInventario.objects.create(
        producto=producto,
        compra=compra,
        proveedor=proveedor,
        numero_lote=numero_lote,
        cantidad_inicial=_q2(cantidad),
        cantidad_actual=_q2(cantidad),
        costo_unitario=_q2(costo_unitario_neto),
        fecha_ingreso=fecha_ingreso,
        fecha_caducidad=fecha_caducidad,
        estado=EstadoLoteChoices.ACTIVO,
    )
    _registrar_movimiento(
        lote=lote,
        tipo=TipoMovimientoInventarioChoices.ENTRADA,
        cantidad=lote.cantidad_inicial,
        costo_unitario=lote.costo_unitario,
        fecha=fecha_ingreso,
        usuario=usuario,
        referencia=referencia or (compra.numero if compra else numero_lote),
        observacion=observacion or f"Ingreso de lote {numero_lote}",
    )
    return lote


@transaction.atomic
def descontar_stock_peps(
    *,
    producto: Producto,
    cantidad: Decimal,
    fecha_operacion: date,
    usuario,
    referencia: str = "",
    observacion: str = "",
) -> list[dict]:
    """Descuenta stock en orden estricto PEPS/FEFO con bloqueo de filas (select_for_update)."""
    lotes = list(
        LoteInventario.objects.select_for_update()
        .filter(
            producto=producto,
            estado=EstadoLoteChoices.ACTIVO,
            cantidad_actual__gt=CERO,
        )
        .filter(Q(fecha_caducidad__isnull=True) | Q(fecha_caducidad__gte=fecha_operacion))
        .order_by(F("fecha_caducidad").asc(nulls_last=True), "fecha_ingreso", "id")
    )

    disponible = sum((lote.cantidad_actual for lote in lotes), CERO)
    if disponible < cantidad:
        raise ErrorValidacionOperacion(
            {
                "stock": [
                    f"Stock insuficiente para {producto.nombre}. "
                    f"Disponible: {disponible:.2f}, requerido: {cantidad:.2f}."
                ]
            },
            f"Stock insuficiente para {producto.nombre} (disponible: {disponible:.2f}).",
            status=422,
        )

    restante = _q2(cantidad)
    consumidos = []
    for lote in lotes:
        if restante <= CERO:
            break
        tomar = min(restante, lote.cantidad_actual)
        lote.cantidad_actual = _q2(lote.cantidad_actual - tomar)
        if lote.cantidad_actual == CERO:
            lote.estado = EstadoLoteChoices.AGOTADO
        lote.save(update_fields=["cantidad_actual", "estado", "modificado"])

        costo_total_linea = _q2(tomar * lote.costo_unitario)
        _registrar_movimiento(
            lote=lote,
            tipo=TipoMovimientoInventarioChoices.SALIDA,
            cantidad=tomar,
            costo_unitario=lote.costo_unitario,
            fecha=fecha_operacion,
            usuario=usuario,
            referencia=referencia,
            observacion=observacion or f"Salida PEPS lote {lote.numero_lote}",
        )
        consumidos.append(
            {
                "lote": lote,
                "cantidad": tomar,
                "costo_unitario": lote.costo_unitario,
                "costo_total": costo_total_linea,
            }
        )
        restante = _q2(restante - tomar)

    return consumidos


@transaction.atomic
def ajustar_lote(lote_id: int, datos: dict, usuario) -> MovimientoInventario:
    """Ajuste manual auditado sobre un lote existente."""
    nueva_cantidad, err_cant = _parsear_decimal(
        datos.get("nueva_cantidad"), "nueva cantidad", permitir_cero=True
    )
    motivo = str(datos.get("motivo") or "").strip()
    fecha, err_fecha = _parsear_fecha(
        datos.get("fecha") or timezone.localdate().isoformat(), "ajuste"
    )
    errores = {}
    if err_cant:
        errores["nueva_cantidad"] = [err_cant]
    if not motivo:
        errores["motivo"] = ["Debes indicar el motivo del ajuste."]
    elif len(motivo) > 255:
        errores["motivo"] = ["El motivo no puede exceder los 255 caracteres."]
    if err_fecha:
        errores["fecha"] = [err_fecha]
    if errores:
        raise ErrorValidacionOperacion(errores)

    lote = (
        LoteInventario.objects.select_for_update()
        .select_related("producto")
        .filter(pk=lote_id)
        .first()
    )
    if lote is None:
        raise ErrorValidacionOperacion({}, "El lote indicado no existe.", status=404)
    if lote.estado == EstadoLoteChoices.ANULADO:
        raise ErrorValidacionOperacion(
            {"estado": ["No se puede ajustar un lote anulado."]},
            "El lote está anulado.",
        )

    diferencia = _q2(nueva_cantidad - lote.cantidad_actual)
    if diferencia == CERO:
        raise ErrorValidacionOperacion(
            {"nueva_cantidad": ["La nueva cantidad es igual al stock actual del lote."]},
            "No hay diferencia para ajustar.",
        )

    lote.cantidad_actual = nueva_cantidad
    lote.estado = EstadoLoteChoices.AGOTADO if nueva_cantidad == CERO else EstadoLoteChoices.ACTIVO
    lote.save(update_fields=["cantidad_actual", "estado", "modificado"])

    tipo_mov = (
        TipoMovimientoInventarioChoices.AJUSTE_ENTRADA
        if diferencia > CERO
        else TipoMovimientoInventarioChoices.AJUSTE_SALIDA
    )
    return _registrar_movimiento(
        lote=lote,
        tipo=tipo_mov,
        cantidad=abs(diferencia),
        costo_unitario=lote.costo_unitario,
        fecha=fecha,
        usuario=usuario,
        referencia=f"AJU-{lote.numero_lote}",
        observacion=f"Ajuste manual: {motivo}",
    )


@transaction.atomic
def registrar_merma_lote(lote_id: int, datos: dict, usuario):
    """Registra una merma en un lote y genera su comprobante contable (6.5.1 vs Inventario)."""
    motivo = str(datos.get("motivo") or "").strip()
    fecha, err_fecha = _parsear_fecha(
        datos.get("fecha") or timezone.localdate().isoformat(), "merma"
    )
    errores = {}
    if not motivo:
        errores["motivo"] = ["Debes indicar el motivo de la merma."]
    elif len(motivo) > 255:
        errores["motivo"] = ["El motivo no puede exceder los 255 caracteres."]
    if err_fecha:
        errores["fecha"] = [err_fecha]

    cantidad_raw = datos.get("cantidad")
    cantidad_solicitada = None
    if cantidad_raw not in (None, ""):
        cantidad_solicitada, err_cant = _parsear_decimal(cantidad_raw, "cantidad de merma")
        if err_cant:
            errores["cantidad"] = [err_cant]

    if errores:
        raise ErrorValidacionOperacion(errores)

    lote = (
        LoteInventario.objects.select_for_update()
        .select_related("producto")
        .filter(pk=lote_id)
        .first()
    )
    if lote is None:
        raise ErrorValidacionOperacion({}, "El lote indicado no existe.", status=404)
    if lote.estado == EstadoLoteChoices.ANULADO:
        raise ErrorValidacionOperacion(
            {"estado": ["No se puede registrar merma sobre un lote anulado."]},
            "El lote está anulado.",
        )
    if lote.cantidad_actual <= CERO:
        raise ErrorValidacionOperacion(
            {"cantidad": ["El lote no tiene stock disponible para dar de baja."]},
            "Lote sin stock disponible.",
        )

    cantidad = cantidad_solicitada if cantidad_solicitada is not None else lote.cantidad_actual
    if cantidad > lote.cantidad_actual:
        raise ErrorValidacionOperacion(
            {"cantidad": [f"La cantidad excede el saldo del lote ({lote.cantidad_actual:.2f})."]},
            "Cantidad superior al stock del lote.",
        )

    lote.cantidad_actual = _q2(lote.cantidad_actual - cantidad)
    if lote.cantidad_actual == CERO:
        lote.estado = EstadoLoteChoices.AGOTADO
    lote.save(update_fields=["cantidad_actual", "estado", "modificado"])

    movimiento = _registrar_movimiento(
        lote=lote,
        tipo=TipoMovimientoInventarioChoices.MERMA,
        cantidad=cantidad,
        costo_unitario=lote.costo_unitario,
        fecha=fecha,
        usuario=usuario,
        referencia=f"MER-{lote.numero_lote}",
        observacion=f"Merma: {motivo}",
    )

    comprobante = None
    if movimiento.costo_total > CERO:
        cuenta_merma = _obtener_cuenta(CUENTA_MERMA)
        cuenta_inv = _cuenta_inventario_producto(lote.producto)
        comprobante = _crear_comprobante_operacion(
            {
                "tipo": TipoComprobanteChoices.TRASPASO,
                "fecha": fecha,
                "concepto": (
                    f"Merma inventario {lote.producto.nombre} ({lote.numero_lote}) - {motivo}"
                )[:255],
                "referencia": f"MER-{lote.numero_lote}",
                "confirmar": True,
                "lineas": [
                    {
                        "cuenta_id": cuenta_merma.id,
                        "descripcion": f"Pérdida por merma {lote.producto.codigo}",
                        "debe": movimiento.costo_total,
                        "haber": CERO,
                    },
                    {
                        "cuenta_id": cuenta_inv.id,
                        "descripcion": f"Baja lote {lote.numero_lote}",
                        "debe": CERO,
                        "haber": movimiento.costo_total,
                    },
                ],
            },
            usuario,
        )

    return movimiento, comprobante


# ==================== COMPRAS ====================


@transaction.atomic
def crear_compra(datos: dict, usuario) -> Compra:
    """Crea una compra en el servidor recalculando IVA/neto y opcionalmente recibiéndola."""
    if not isinstance(datos, dict):
        raise ErrorValidacionOperacion({"general": ["El cuerpo JSON no es válido."]}, status=400)

    errores: dict[str, list[str]] = {}
    proveedor_id = _parsear_entero_positivo(datos.get("proveedor_id"))
    proveedor = None
    if not proveedor_id:
        errores["proveedor_id"] = ["Selecciona un proveedor."]
    else:
        proveedor = Proveedor.objects.filter(pk=proveedor_id, activo=True).first()
        if proveedor is None:
            errores["proveedor_id"] = ["El proveedor seleccionado no existe o está inactivo."]

    fecha, err_fecha = _parsear_fecha(datos.get("fecha"), "compra")
    if err_fecha:
        errores["fecha"] = [err_fecha]

    condicion_pago = str(datos.get("condicion_pago") or CondicionPagoChoices.CONTADO).strip()
    if condicion_pago not in CondicionPagoChoices.values:
        errores["condicion_pago"] = ["Selecciona una condición de pago válida."]

    metodo_pago = str(datos.get("metodo_pago") or MetodoPagoCompraChoices.EFECTIVO).strip()
    if metodo_pago not in MetodoPagoCompraChoices.values:
        errores["metodo_pago"] = ["Selecciona un método de pago válido."]

    fecha_vencimiento, err_venc = _parsear_fecha(
        datos.get("fecha_vencimiento"),
        "vencimiento",
        obligatorio=(condicion_pago == CondicionPagoChoices.CREDITO),
    )
    if err_venc:
        errores["fecha_vencimiento"] = [err_venc]
    elif fecha and fecha_vencimiento and fecha_vencimiento < fecha:
        errores["fecha_vencimiento"] = [
            "La fecha de vencimiento no puede ser anterior a la fecha de compra."
        ]

    numero_factura = str(datos.get("numero_factura") or "").strip()
    if len(numero_factura) > 50:
        errores["numero_factura"] = ["El número de factura no puede exceder 50 caracteres."]

    observaciones = str(datos.get("observaciones") or "").strip()
    con_factura = _parsear_bool(datos.get("con_factura"), defecto=True)
    recibir_inmediato = _parsear_bool(datos.get("recibir_inmediato"), defecto=False)

    detalles_raw = datos.get("detalles")
    if not isinstance(detalles_raw, list) or not detalles_raw:
        errores["detalles"] = ["Agrega al menos un producto a la compra."]

    if errores:
        raise ErrorValidacionOperacion(errores)

    prod_ids = {
        pid
        for item in detalles_raw
        if isinstance(item, dict) and (pid := _parsear_entero_positivo(item.get("producto_id")))
    }
    productos_mapa = {p.id: p for p in Producto.objects.filter(id__in=prod_ids)}

    detalles_limpios = []
    total_bruto = CERO
    for idx, item in enumerate(detalles_raw, start=1):
        prefijo = f"Línea {idx}"
        if not isinstance(item, dict):
            errores.setdefault("detalles", []).append(f"{prefijo}: estructura inválida.")
            continue
        pid = _parsear_entero_positivo(item.get("producto_id"))
        producto = productos_mapa.get(pid) if pid else None
        if producto is None:
            errores.setdefault("detalles", []).append(f"{prefijo}: producto inválido.")
        elif not producto.activo:
            errores.setdefault("detalles", []).append(
                f"{prefijo}: el producto {producto.nombre} está inactivo."
            )

        cantidad, err_cant = _parsear_decimal(item.get("cantidad"), f"{prefijo} (cantidad)")
        if err_cant:
            errores.setdefault("detalles", []).append(err_cant)

        costo_u, err_costo = _parsear_decimal(
            item.get("costo_unitario"), f"{prefijo} (costo unitario)"
        )
        if err_costo:
            errores.setdefault("detalles", []).append(err_costo)

        fecha_cad, err_cad = _parsear_fecha(
            item.get("fecha_caducidad"), f"{prefijo} (caducidad)", obligatorio=False
        )
        if err_cad:
            errores.setdefault("detalles", []).append(err_cad)
        elif fecha and fecha_cad and fecha_cad < fecha:
            errores.setdefault("detalles", []).append(
                f"{prefijo}: la fecha de caducidad no puede ser anterior a la compra."
            )

        if producto and cantidad and costo_u:
            subtotal = _q2(cantidad * costo_u)
            costo_neto = _q2(costo_u * TASA_NETO) if con_factura else costo_u
            total_bruto = _q2(total_bruto + subtotal)
            detalles_limpios.append(
                {
                    "producto": producto,
                    "cantidad": cantidad,
                    "costo_unitario": costo_u,
                    "costo_neto_unitario": costo_neto,
                    "subtotal": subtotal,
                    "fecha_caducidad": fecha_cad,
                }
            )

    if errores:
        raise ErrorValidacionOperacion(errores)

    iva = _q2(total_bruto * TASA_IVA) if con_factura else CERO
    subtotal_neto = _q2(total_bruto - iva)

    gestion = fecha.year
    correlativo, numero = _siguiente_numero_compra(gestion)
    compra = Compra.objects.create(
        numero=numero,
        correlativo=correlativo,
        gestion=gestion,
        proveedor=proveedor,
        fecha=fecha,
        fecha_vencimiento=fecha_vencimiento
        if condicion_pago == CondicionPagoChoices.CREDITO
        else None,
        numero_factura=numero_factura,
        con_factura=con_factura,
        condicion_pago=condicion_pago,
        metodo_pago=metodo_pago,
        subtotal_neto=subtotal_neto,
        credito_fiscal_iva=iva,
        total=total_bruto,
        estado=EstadoCompraChoices.PENDIENTE,
        observaciones=observaciones,
        creado_por=usuario,
    )
    DetalleCompra.objects.bulk_create([DetalleCompra(compra=compra, **d) for d in detalles_limpios])

    if recibir_inmediato:
        return recibir_compra(compra.id, {"fecha_recepcion": fecha.isoformat()}, usuario)
    return compra


@transaction.atomic
def recibir_compra(compra_id: int, datos: dict, usuario) -> Compra:
    """Recibe una compra: crea lotes PEPS netos, comprobante y CxP si es a crédito."""
    compra = (
        Compra.objects.select_for_update().select_related("proveedor").filter(pk=compra_id).first()
    )
    if compra is None:
        raise ErrorValidacionOperacion({}, "La compra indicada no existe.", status=404)
    if compra.estado != EstadoCompraChoices.PENDIENTE:
        raise ErrorValidacionOperacion(
            {
                "estado": [
                    "Solo se pueden recibir compras pendientes "
                    f"(estado actual: {compra.get_estado_display()})."
                ]
            },
            "La compra ya fue recibida o anulada.",
        )

    fecha_recepcion, err_fecha = _parsear_fecha(
        (datos or {}).get("fecha_recepcion") or compra.fecha.isoformat(), "recepción"
    )
    if err_fecha:
        raise ErrorValidacionOperacion({"fecha_recepcion": [err_fecha]})

    detalles = list(
        compra.detalles.select_related(
            "producto",
            "producto__cuenta_inventario",
        ).all()
    )
    if not detalles:
        raise ErrorValidacionOperacion(
            {"detalles": ["La compra no tiene líneas de detalle."]},
            "Compra sin productos.",
        )

    # Ingreso de lotes PEPS y agrupación por cuenta de inventario.
    cubetas_inv: dict[int, Decimal] = defaultdict(lambda: CERO)
    for detalle in detalles:
        producto = detalle.producto
        costo_neto = (
            _q2(detalle.costo_unitario * TASA_NETO)
            if compra.con_factura
            else detalle.costo_unitario
        )
        if detalle.costo_neto_unitario != costo_neto:
            detalle.costo_neto_unitario = costo_neto
            detalle.save(update_fields=["costo_neto_unitario", "modificado"])

        ingresar_lote(
            producto=producto,
            cantidad=detalle.cantidad,
            costo_unitario_neto=costo_neto,
            fecha_ingreso=fecha_recepcion,
            usuario=usuario,
            compra=compra,
            proveedor=compra.proveedor,
            fecha_caducidad=detalle.fecha_caducidad,
            referencia=compra.numero,
            observacion=f"Recepción compra {compra.numero} ({compra.proveedor.nombre})",
        )
        producto.precio_compra = detalle.costo_unitario
        producto.save(update_fields=["precio_compra", "modificado"])

        cuenta_inv = _cuenta_inventario_producto(producto)
        costo_linea_neto = (
            _q2(detalle.subtotal * TASA_NETO) if compra.con_factura else detalle.subtotal
        )
        cubetas_inv[cuenta_inv.id] = _q2(cubetas_inv[cuenta_inv.id] + costo_linea_neto)

    cubetas_inv = _reconciliar_cubetas(cubetas_inv, compra.subtotal_neto)

    lineas_asiento = []
    for cuenta_id, monto in cubetas_inv.items():
        lineas_asiento.append(
            {
                "cuenta_id": cuenta_id,
                "descripcion": f"Ingreso inventario compra {compra.numero}",
                "debe": monto,
                "haber": CERO,
            }
        )

    if compra.con_factura and compra.credito_fiscal_iva > CERO:
        cuenta_iva = _obtener_cuenta(CUENTA_CREDITO_FISCAL_IVA)
        lineas_asiento.append(
            {
                "cuenta_id": cuenta_iva.id,
                "descripcion": f"Crédito Fiscal IVA 13% compra {compra.numero}",
                "debe": compra.credito_fiscal_iva,
                "haber": CERO,
            }
        )

    if compra.condicion_pago == CondicionPagoChoices.CREDITO:
        cuenta_contra = _obtener_cuenta(CUENTA_CXP)
        tipo_comp = TipoComprobanteChoices.TRASPASO
        desc_contra = f"Cuenta por pagar proveedor {compra.proveedor.nombre}"
    else:
        cuenta_contra = _cuenta_pago_contado(compra.metodo_pago)
        tipo_comp = TipoComprobanteChoices.EGRESO
        desc_contra = f"Pago {compra.get_metodo_pago_display().lower()} compra {compra.numero}"

    lineas_asiento.append(
        {
            "cuenta_id": cuenta_contra.id,
            "descripcion": desc_contra[:255],
            "debe": CERO,
            "haber": compra.total,
        }
    )

    comprobante = _crear_comprobante_operacion(
        {
            "tipo": tipo_comp,
            "fecha": fecha_recepcion,
            "concepto": f"Compra {compra.numero} - {compra.proveedor.nombre}"[:255],
            "referencia": compra.numero_factura or compra.numero,
            "proveedor_id": compra.proveedor_id,
            "confirmar": True,
            "lineas": lineas_asiento,
        },
        usuario,
    )

    cuenta_cartera = None
    if compra.condicion_pago == CondicionPagoChoices.CREDITO:
        cuenta_cartera = _crear_cartera_operacion(
            {
                "tipo": TipoCarteraChoices.POR_PAGAR,
                "numero_documento": f"CXP-{compra.numero}",
                "proveedor_id": compra.proveedor_id,
                "comprobante_id": comprobante.id,
                "fecha_emision": fecha_recepcion.isoformat(),
                "fecha_vencimiento": (compra.fecha_vencimiento or fecha_recepcion).isoformat(),
                "descripcion": f"Compra a crédito {compra.numero} ({compra.proveedor.nombre})"[
                    :255
                ],
                "monto_total": str(compra.total),
            },
            usuario,
        )

    compra.estado = EstadoCompraChoices.RECIBIDA
    compra.recibido_por = usuario
    compra.fecha_recepcion = fecha_recepcion
    compra.comprobante = comprobante
    compra.cuenta_cartera = cuenta_cartera
    compra.save(
        update_fields=[
            "estado",
            "recibido_por",
            "fecha_recepcion",
            "comprobante",
            "cuenta_cartera",
            "modificado",
        ]
    )
    return compra


@transaction.atomic
def anular_compra(compra_id: int, motivo: str, usuario) -> Compra:
    """Anula una compra pendiente o recibida (solo si sus lotes no fueron consumidos ni pagados)."""
    motivo_limpio = str(motivo or "").strip()
    if not motivo_limpio:
        raise ErrorValidacionOperacion(
            {"motivo": ["Debes indicar el motivo de la anulación."]},
            "Falta el motivo de anulación.",
        )

    compra = Compra.objects.select_for_update().filter(pk=compra_id).first()
    if compra is None:
        raise ErrorValidacionOperacion({}, "La compra indicada no existe.", status=404)
    if compra.estado == EstadoCompraChoices.ANULADA:
        raise ErrorValidacionOperacion(
            {"estado": ["La compra ya se encuentra anulada."]},
            "La compra ya fue anulada.",
        )

    if compra.estado == EstadoCompraChoices.RECIBIDA:
        if compra.cuenta_cartera and compra.cuenta_cartera.monto_pagado > CERO:
            raise ErrorValidacionOperacion(
                {
                    "cartera": [
                        "No se puede anular la compra porque ya tiene pagos registrados en cartera."
                    ]
                },
                "Compra con pagos registrados.",
            )

        lotes = list(LoteInventario.objects.select_for_update().filter(compra=compra))
        for lote in lotes:
            if lote.cantidad_actual != lote.cantidad_inicial:
                raise ErrorValidacionOperacion(
                    {
                        "lotes": [
                            f"El lote {lote.numero_lote} ya tuvo movimientos o ventas "
                            "y no se puede revertir."
                        ]
                    },
                    "Uno o más lotes ya fueron consumidos.",
                )

        fecha_hoy = timezone.localdate()
        for lote in lotes:
            cantidad_revertir = lote.cantidad_actual
            lote.cantidad_actual = CERO
            lote.estado = EstadoLoteChoices.ANULADO
            lote.save(update_fields=["cantidad_actual", "estado", "modificado"])
            _registrar_movimiento(
                lote=lote,
                tipo=TipoMovimientoInventarioChoices.ANULACION,
                cantidad=cantidad_revertir,
                costo_unitario=lote.costo_unitario,
                fecha=fecha_hoy,
                usuario=usuario,
                referencia=f"ANU-{compra.numero}",
                observacion=f"Anulación compra {compra.numero}: {motivo_limpio}",
            )

        if compra.comprobante and compra.comprobante.estado != EstadoComprobanteChoices.ANULADO:
            anular_comprobante(
                compra.comprobante_id,
                f"Anulación compra {compra.numero}: {motivo_limpio}"[:255],
                usuario,
            )
        if compra.cuenta_cartera and compra.cuenta_cartera.estado != EstadoCarteraChoices.ANULADA:
            anular_cuenta_cartera(compra.cuenta_cartera_id, usuario)

    compra.estado = EstadoCompraChoices.ANULADA
    compra.anulado_por = usuario
    compra.motivo_anulacion = motivo_limpio[:255]
    compra.save(update_fields=["estado", "anulado_por", "motivo_anulacion", "modificado"])
    return compra


# ==================== PUNTO DE VENTA (POS) ====================


@transaction.atomic
def registrar_venta(datos: dict, usuario) -> Venta:
    """Registra venta POS recalculando en servidor, descontando PEPS y contabilizando."""
    if not isinstance(datos, dict):
        raise ErrorValidacionOperacion({"general": ["El cuerpo JSON no es válido."]}, status=400)

    errores: dict[str, list[str]] = {}
    fecha, err_fecha = _parsear_fecha(
        datos.get("fecha") or timezone.localdate().isoformat(), "venta"
    )
    if err_fecha:
        errores["fecha"] = [err_fecha]

    condicion_pago = str(datos.get("condicion_pago") or CondicionPagoChoices.CONTADO).strip()
    if condicion_pago not in CondicionPagoChoices.values:
        errores["condicion_pago"] = ["Selecciona una condición de pago válida."]

    metodo_pago = str(datos.get("metodo_pago") or MetodoPagoVentaChoices.EFECTIVO).strip()
    if metodo_pago not in MetodoPagoVentaChoices.values:
        errores["metodo_pago"] = ["Selecciona un método de pago válido."]

    cliente_id_raw = datos.get("cliente_id")
    cliente = None
    if condicion_pago == CondicionPagoChoices.CREDITO:
        cliente_id = _parsear_entero_positivo(cliente_id_raw)
        if not cliente_id:
            errores["cliente_id"] = ["Selecciona un cliente para ventas a crédito."]
        else:
            cliente = Cliente.objects.filter(pk=cliente_id, activo=True).first()
            if cliente is None:
                errores["cliente_id"] = ["El cliente seleccionado no existe o está inactivo."]
    elif cliente_id_raw not in (None, ""):
        cliente_id = _parsear_entero_positivo(cliente_id_raw)
        if not cliente_id:
            errores["cliente_id"] = ["Cliente inválido."]
        else:
            cliente = Cliente.objects.filter(pk=cliente_id, activo=True).first()
            if cliente is None:
                errores["cliente_id"] = ["El cliente seleccionado no existe o está inactivo."]

    fecha_vencimiento, err_venc = _parsear_fecha(
        datos.get("fecha_vencimiento"),
        "vencimiento",
        obligatorio=(condicion_pago == CondicionPagoChoices.CREDITO),
    )
    if err_venc:
        errores["fecha_vencimiento"] = [err_venc]
    elif fecha and fecha_vencimiento and fecha_vencimiento < fecha:
        errores["fecha_vencimiento"] = [
            "La fecha de vencimiento no puede ser anterior a la fecha de venta."
        ]

    con_factura = _parsear_bool(datos.get("con_factura"), defecto=True)
    observaciones = str(datos.get("observaciones") or "").strip()

    detalles_raw = datos.get("detalles")
    if not isinstance(detalles_raw, list) or not detalles_raw:
        errores["detalles"] = ["Agrega al menos un producto al carrito."]

    if errores:
        raise ErrorValidacionOperacion(errores)

    prod_ids = {
        pid
        for item in detalles_raw
        if isinstance(item, dict) and (pid := _parsear_entero_positivo(item.get("producto_id")))
    }
    productos_mapa = {
        p.id: p
        for p in Producto.objects.select_related(
            "cuenta_inventario", "cuenta_costo_venta", "cuenta_ingreso"
        ).filter(id__in=prod_ids)
    }

    lineas_validadas = []
    for idx, item in enumerate(detalles_raw, start=1):
        prefijo = f"Ítem {idx}"
        if not isinstance(item, dict):
            errores.setdefault("detalles", []).append(f"{prefijo}: estructura inválida.")
            continue
        pid = _parsear_entero_positivo(item.get("producto_id"))
        producto = productos_mapa.get(pid) if pid else None
        if producto is None:
            errores.setdefault("detalles", []).append(f"{prefijo}: producto inválido.")
        elif not producto.activo:
            errores.setdefault("detalles", []).append(
                f"{prefijo}: el producto {producto.nombre} está inactivo."
            )

        cantidad, err_cant = _parsear_decimal(item.get("cantidad"), f"{prefijo} (cantidad)")
        if err_cant:
            errores.setdefault("detalles", []).append(err_cant)

        precio_raw = item.get("precio_unitario")
        precio_u = None
        if precio_raw in (None, "") and producto is not None:
            precio_u = producto.precio_venta
        else:
            precio_u, err_precio = _parsear_decimal(precio_raw, f"{prefijo} (precio unitario)")
            if err_precio:
                errores.setdefault("detalles", []).append(err_precio)

        if producto and cantidad and precio_u:
            lineas_validadas.append(
                {
                    "producto": producto,
                    "cantidad": cantidad,
                    "precio_unitario": precio_u,
                }
            )

    if errores:
        raise ErrorValidacionOperacion(errores)

    gestion = fecha.year
    correlativo, numero = _siguiente_numero_venta(gestion)

    venta = Venta.objects.create(
        numero=numero,
        correlativo=correlativo,
        gestion=gestion,
        cliente=cliente,
        fecha=fecha,
        fecha_vencimiento=fecha_vencimiento
        if condicion_pago == CondicionPagoChoices.CREDITO
        else None,
        con_factura=con_factura,
        condicion_pago=condicion_pago,
        metodo_pago=metodo_pago,
        total=Decimal("0.01"),  # Placeholder dentro de la misma transacción atómica.
        estado=EstadoVentaChoices.COMPLETADA,
        observaciones=observaciones,
        creado_por=usuario,
    )

    total_venta = CERO
    costo_total_peps = CERO
    cubetas_ingreso: dict[int, Decimal] = defaultdict(lambda: CERO)
    cubetas_cmv: dict[int, Decimal] = defaultdict(lambda: CERO)
    cubetas_inv: dict[int, Decimal] = defaultdict(lambda: CERO)
    detalles_a_crear = []

    for item in lineas_validadas:
        producto = item["producto"]
        cantidad = item["cantidad"]
        precio_u = item["precio_unitario"]

        consumidos = descontar_stock_peps(
            producto=producto,
            cantidad=cantidad,
            fecha_operacion=fecha,
            usuario=usuario,
            referencia=numero,
            observacion=f"Venta POS {numero}",
        )

        cuenta_ing = _cuenta_ingreso_producto(producto)
        cuenta_cmv = _cuenta_costo_venta_producto(producto)
        cuenta_inv = _cuenta_inventario_producto(producto)

        for lote_info in consumidos:
            subtotal_linea = _q2(lote_info["cantidad"] * precio_u)
            costo_linea = lote_info["costo_total"]
            total_venta = _q2(total_venta + subtotal_linea)
            costo_total_peps = _q2(costo_total_peps + costo_linea)

            ingreso_linea = _q2(subtotal_linea * TASA_NETO) if con_factura else subtotal_linea
            cubetas_ingreso[cuenta_ing.id] = _q2(cubetas_ingreso[cuenta_ing.id] + ingreso_linea)
            if costo_linea > CERO:
                cubetas_cmv[cuenta_cmv.id] = _q2(cubetas_cmv[cuenta_cmv.id] + costo_linea)
                cubetas_inv[cuenta_inv.id] = _q2(cubetas_inv[cuenta_inv.id] + costo_linea)

            detalles_a_crear.append(
                DetalleVenta(
                    venta=venta,
                    producto=producto,
                    lote=lote_info["lote"],
                    cantidad=lote_info["cantidad"],
                    precio_unitario=precio_u,
                    costo_unitario_peps=lote_info["costo_unitario"],
                    subtotal=subtotal_linea,
                    costo_total=costo_linea,
                )
            )

    DetalleVenta.objects.bulk_create(detalles_a_crear)

    iva = _q2(total_venta * TASA_IVA) if con_factura else CERO
    subtotal_neto = _q2(total_venta - iva)
    it = _q2(total_venta * TASA_IT) if con_factura else CERO

    cubetas_ingreso = _reconciliar_cubetas(cubetas_ingreso, subtotal_neto)

    # Construcción del asiento contable cuadrado (DEBE primero, HABER después).
    lineas_debe = []
    lineas_haber = []
    if condicion_pago == CondicionPagoChoices.CREDITO:
        cuenta_cobro = _obtener_cuenta(CUENTA_CXC)
        tipo_comp = TipoComprobanteChoices.TRASPASO
        desc_cobro = f"Cuenta por cobrar {cliente.nombre if cliente else ''}".strip()
    else:
        cuenta_cobro = _cuenta_pago_contado(metodo_pago)
        tipo_comp = TipoComprobanteChoices.INGRESO
        desc_cobro = f"Cobro {venta.get_metodo_pago_display().lower()} venta {numero}"

    lineas_debe.append(
        {
            "cuenta_id": cuenta_cobro.id,
            "descripcion": desc_cobro[:255],
            "debe": total_venta,
            "haber": CERO,
        }
    )

    for cuenta_id, monto in cubetas_ingreso.items():
        lineas_haber.append(
            {
                "cuenta_id": cuenta_id,
                "descripcion": f"Ingreso por venta {numero}",
                "debe": CERO,
                "haber": monto,
            }
        )

    if con_factura and iva > CERO:
        cuenta_debito_iva = _obtener_cuenta(CUENTA_DEBITO_FISCAL_IVA)
        lineas_haber.append(
            {
                "cuenta_id": cuenta_debito_iva.id,
                "descripcion": f"Débito Fiscal IVA 13% venta {numero}",
                "debe": CERO,
                "haber": iva,
            }
        )

    if con_factura and it > CERO:
        cuenta_gasto_it = _obtener_cuenta(CUENTA_GASTO_IT)
        cuenta_it_pagar = _obtener_cuenta(CUENTA_IT_POR_PAGAR)
        lineas_debe.append(
            {
                "cuenta_id": cuenta_gasto_it.id,
                "descripcion": f"Gasto IT 3% venta {numero}",
                "debe": it,
                "haber": CERO,
            }
        )
        lineas_haber.append(
            {
                "cuenta_id": cuenta_it_pagar.id,
                "descripcion": f"IT por pagar 3% venta {numero}",
                "debe": CERO,
                "haber": it,
            }
        )

    if costo_total_peps > CERO:
        for cuenta_id, monto in cubetas_cmv.items():
            lineas_debe.append(
                {
                    "cuenta_id": cuenta_id,
                    "descripcion": f"Costo de mercaderías vendidas {numero}",
                    "debe": monto,
                    "haber": CERO,
                }
            )
        for cuenta_id, monto in cubetas_inv.items():
            lineas_haber.append(
                {
                    "cuenta_id": cuenta_id,
                    "descripcion": f"Salida PEPS inventario venta {numero}",
                    "debe": CERO,
                    "haber": monto,
                }
            )

    lineas_asiento = lineas_debe + lineas_haber

    comprobante = _crear_comprobante_operacion(
        {
            "tipo": tipo_comp,
            "fecha": fecha,
            "concepto": f"Venta POS {numero}" + (f" - {cliente.nombre}" if cliente else "")[:200],
            "referencia": numero,
            "cliente_id": cliente.id if cliente else None,
            "confirmar": True,
            "lineas": lineas_asiento,
        },
        usuario,
    )

    cuenta_cartera = None
    if condicion_pago == CondicionPagoChoices.CREDITO and cliente is not None:
        cuenta_cartera = _crear_cartera_operacion(
            {
                "tipo": TipoCarteraChoices.POR_COBRAR,
                "numero_documento": f"CXC-{numero}",
                "cliente_id": cliente.id,
                "comprobante_id": comprobante.id,
                "fecha_emision": fecha.isoformat(),
                "fecha_vencimiento": (fecha_vencimiento or fecha).isoformat(),
                "descripcion": f"Venta a crédito {numero} ({cliente.nombre})"[:255],
                "monto_total": str(total_venta),
            },
            usuario,
        )

    venta.subtotal_neto = subtotal_neto
    venta.debito_fiscal_iva = iva
    venta.impuesto_it = it
    venta.total = total_venta
    venta.costo_total_peps = costo_total_peps
    venta.comprobante = comprobante
    venta.cuenta_cartera = cuenta_cartera
    venta.save(
        update_fields=[
            "subtotal_neto",
            "debito_fiscal_iva",
            "impuesto_it",
            "total",
            "costo_total_peps",
            "comprobante",
            "cuenta_cartera",
            "modificado",
        ]
    )
    return venta


@transaction.atomic
def anular_venta(venta_id: int, motivo: str, usuario) -> Venta:
    """Anula una venta devolviendo exactamente la cantidad consumida a cada lote PEPS original."""
    motivo_limpio = str(motivo or "").strip()
    if not motivo_limpio:
        raise ErrorValidacionOperacion(
            {"motivo": ["Debes indicar el motivo de la anulación."]},
            "Falta el motivo de anulación.",
        )

    venta = Venta.objects.select_for_update().filter(pk=venta_id).first()
    if venta is None:
        raise ErrorValidacionOperacion({}, "La venta indicada no existe.", status=404)
    if venta.estado == EstadoVentaChoices.ANULADA:
        raise ErrorValidacionOperacion(
            {"estado": ["La venta ya se encuentra anulada."]},
            "La venta ya fue anulada.",
        )

    if venta.cuenta_cartera and venta.cuenta_cartera.monto_pagado > CERO:
        raise ErrorValidacionOperacion(
            {
                "cartera": [
                    "No se puede anular la venta porque ya tiene cobros registrados en cartera."
                ]
            },
            "Venta con cobros registrados.",
        )

    fecha_hoy = timezone.localdate()
    detalles = list(venta.detalles.select_related("lote", "producto").all())
    for detalle in detalles:
        lote = LoteInventario.objects.select_for_update().get(pk=detalle.lote_id)
        lote.cantidad_actual = _q2(lote.cantidad_actual + detalle.cantidad)
        if lote.estado == EstadoLoteChoices.AGOTADO and lote.cantidad_actual > CERO:
            lote.estado = EstadoLoteChoices.ACTIVO
        lote.save(update_fields=["cantidad_actual", "estado", "modificado"])
        _registrar_movimiento(
            lote=lote,
            tipo=TipoMovimientoInventarioChoices.ANULACION,
            cantidad=detalle.cantidad,
            costo_unitario=detalle.costo_unitario_peps,
            fecha=fecha_hoy,
            usuario=usuario,
            referencia=f"ANU-{venta.numero}",
            observacion=f"Anulación venta {venta.numero}: {motivo_limpio}",
        )

    if venta.comprobante and venta.comprobante.estado != EstadoComprobanteChoices.ANULADO:
        anular_comprobante(
            venta.comprobante_id,
            f"Anulación venta {venta.numero}: {motivo_limpio}"[:255],
            usuario,
        )
    if venta.cuenta_cartera and venta.cuenta_cartera.estado != EstadoCarteraChoices.ANULADA:
        anular_cuenta_cartera(venta.cuenta_cartera_id, usuario)

    venta.estado = EstadoVentaChoices.ANULADA
    venta.anulado_por = usuario
    venta.motivo_anulacion = motivo_limpio[:255]
    venta.save(update_fields=["estado", "anulado_por", "motivo_anulacion", "modificado"])
    return venta
