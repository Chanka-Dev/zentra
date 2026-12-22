from datetime import date
from decimal import Decimal, InvalidOperation

from django.db import transaction

from comprobantes.models import Comprobante

from .models import (
    Cliente,
    CuentaCartera,
    EstadoCarteraChoices,
    MetodoPagoChoices,
    MovimientoCartera,
    Proveedor,
    TipoCarteraChoices,
)

CERO = Decimal("0.00")


class ErrorValidacionCartera(Exception):
    """Error de dominio con estructura compatible con las respuestas JSON de Contable."""

    def __init__(self, errores: dict, mensaje: str = "Revisa los datos ingresados."):
        super().__init__(mensaje)
        self.errores = errores
        self.mensaje = mensaje


def _parsear_fecha(valor, campo: str) -> tuple[date | None, str | None]:
    texto = str(valor or "").strip()
    try:
        fecha = date.fromisoformat(texto)
    except ValueError:
        return None, f"Ingresa una fecha válida en formato YYYY-MM-DD para {campo}."
    if fecha.isoformat() != texto:
        return None, f"Ingresa una fecha válida en formato YYYY-MM-DD para {campo}."
    return fecha, None


def _parsear_monto_positivo(valor, campo: str) -> tuple[Decimal | None, str | None]:
    texto = str(valor if valor is not None else "").strip().replace(",", "")
    if not texto:
        return None, f"Ingresa un importe válido para {campo}."
    try:
        monto = Decimal(texto)
    except InvalidOperation:
        return None, f"Ingresa un importe numérico válido para {campo}."
    if monto.is_nan() or monto.is_infinite():
        return None, f"El importe de {campo} no es válido."
    monto = monto.quantize(Decimal("0.01"))
    if monto <= CERO:
        return None, f"El importe de {campo} debe ser mayor a cero."
    if monto >= Decimal("1000000000000.00"):
        return None, f"El importe de {campo} excede el límite permitido."
    return monto, None


def _parsear_entero_positivo(valor) -> int | None:
    if valor in (None, ""):
        return None
    try:
        entero = int(valor)
    except (TypeError, ValueError):
        return None
    return entero if entero > 0 else None


def crear_cuenta_cartera(datos: dict, usuario) -> CuentaCartera:
    """Crea una cuenta por cobrar o por pagar dentro de una transacción atómica."""
    if not isinstance(datos, dict):
        raise ErrorValidacionCartera({"general": ["El cuerpo JSON no es válido."]})

    errores: dict[str, list[str]] = {}
    tipo = str(datos.get("tipo") or "").strip()
    if tipo not in TipoCarteraChoices.values:
        errores["tipo"] = ["Selecciona un tipo de cuenta válido (por cobrar o por pagar)."]

    numero_documento = str(datos.get("numero_documento") or "").strip()
    if not numero_documento:
        errores["numero_documento"] = ["Ingresa el número de documento."]
    elif len(numero_documento) > 40:
        errores["numero_documento"] = ["El número de documento no debe exceder 40 caracteres."]
    elif CuentaCartera.objects.filter(numero_documento=numero_documento).exists():
        errores["numero_documento"] = ["Ya existe una cuenta con ese número de documento."]

    descripcion = str(datos.get("descripcion") or "").strip()
    if not descripcion:
        errores["descripcion"] = ["Ingresa la descripción de la cuenta."]
    elif len(descripcion) > 255:
        errores["descripcion"] = ["La descripción no debe exceder 255 caracteres."]

    fecha_emision, err_emi = _parsear_fecha(datos.get("fecha_emision"), "fecha de emisión")
    fecha_vencimiento, err_ven = _parsear_fecha(
        datos.get("fecha_vencimiento"), "fecha de vencimiento"
    )
    if err_emi:
        errores["fecha_emision"] = [err_emi]
    if err_ven:
        errores["fecha_vencimiento"] = [err_ven]
    if fecha_emision and fecha_vencimiento and fecha_vencimiento < fecha_emision:
        errores["fecha_vencimiento"] = [
            "La fecha de vencimiento no puede ser anterior a la emisión."
        ]

    monto_total, err_monto = _parsear_monto_positivo(datos.get("monto_total"), "monto total")
    if err_monto:
        errores["monto_total"] = [err_monto]

    cliente = None
    proveedor = None
    if tipo == TipoCarteraChoices.POR_COBRAR:
        cliente_id = _parsear_entero_positivo(datos.get("cliente_id"))
        if not cliente_id:
            errores["cliente_id"] = ["Selecciona un cliente."]
        else:
            cliente = Cliente.objects.filter(pk=cliente_id, activo=True).first()
            if cliente is None:
                errores["cliente_id"] = ["El cliente seleccionado no existe o está inactivo."]
    elif tipo == TipoCarteraChoices.POR_PAGAR:
        proveedor_id = _parsear_entero_positivo(datos.get("proveedor_id"))
        if not proveedor_id:
            errores["proveedor_id"] = ["Selecciona un proveedor."]
        else:
            proveedor = Proveedor.objects.filter(pk=proveedor_id, activo=True).first()
            if proveedor is None:
                errores["proveedor_id"] = ["El proveedor seleccionado no existe o está inactivo."]

    comprobante = None
    comp_raw = datos.get("comprobante_id")
    if comp_raw not in (None, ""):
        comp_id = _parsear_entero_positivo(comp_raw)
        if not comp_id:
            errores["comprobante_id"] = ["El comprobante indicado no es válido."]
        else:
            comprobante = Comprobante.objects.filter(pk=comp_id).first()
            if comprobante is None:
                errores["comprobante_id"] = ["El comprobante seleccionado no existe."]

    if errores:
        raise ErrorValidacionCartera(errores)

    with transaction.atomic():
        return CuentaCartera.objects.create(
            tipo=tipo,
            numero_documento=numero_documento,
            cliente=cliente,
            proveedor=proveedor,
            comprobante=comprobante,
            fecha_emision=fecha_emision,
            fecha_vencimiento=fecha_vencimiento,
            descripcion=descripcion,
            monto_total=monto_total,
            monto_pagado=CERO,
            saldo_pendiente=monto_total,
            estado=EstadoCarteraChoices.PENDIENTE,
            creado_por=usuario,
        )


def _generar_comprobante_movimiento(
    cuenta: CuentaCartera,
    fecha: date,
    monto: Decimal,
    metodo_pago: str,
    referencia: str,
    usuario,
):
    """Genera y confirma el comprobante contable asociado a un cobro o pago de cartera."""
    from comprobantes.models import TipoComprobanteChoices
    from comprobantes.services import ErrorValidacionComprobante, crear_comprobante
    from cuentas.models import PlanCuenta

    codigo_liquidez = "1.1.1.01" if metodo_pago == MetodoPagoChoices.EFECTIVO else "1.1.1.04"
    es_cobro = cuenta.tipo == TipoCarteraChoices.POR_COBRAR
    codigo_contrapartida = "1.1.2.01" if es_cobro else "2.1.1"

    cuentas = {
        c.codigo: c
        for c in PlanCuenta.objects.filter(
            codigo__in=(codigo_liquidez, codigo_contrapartida),
            activa=True,
            acepta_movimientos=True,
        )
    }
    faltantes = [
        cod for cod in (codigo_liquidez, codigo_contrapartida) if cod not in cuentas
    ]
    if faltantes:
        raise ErrorValidacionCartera(
            {
                "contabilidad": [
                    f"Falta configurar o activar las cuentas contables requeridas: "
                    f"{', '.join(faltantes)}."
                ]
            },
            "Falta configurar el plan de cuentas para contabilizar el movimiento.",
        )

    monto_str = f"{monto:.2f}"
    if es_cobro:
        nombre_tercero = cuenta.cliente.nombre if cuenta.cliente_id else ""
        datos_comp = {
            "tipo": TipoComprobanteChoices.INGRESO,
            "fecha": fecha.isoformat(),
            "concepto": f"Cobro cartera {cuenta.numero_documento} - {nombre_tercero}"[:255],
            "referencia": (referencia or cuenta.numero_documento)[:100],
            "cliente_id": cuenta.cliente_id,
            "confirmar": True,
            "lineas": [
                {
                    "cuenta_id": cuentas[codigo_liquidez].id,
                    "descripcion": f"Cobro {cuenta.numero_documento}",
                    "debe": monto_str,
                    "haber": "0.00",
                },
                {
                    "cuenta_id": cuentas[codigo_contrapartida].id,
                    "descripcion": f"Cancelación CxC {cuenta.numero_documento}",
                    "debe": "0.00",
                    "haber": monto_str,
                },
            ],
        }
    else:
        nombre_tercero = cuenta.proveedor.nombre if cuenta.proveedor_id else ""
        datos_comp = {
            "tipo": TipoComprobanteChoices.EGRESO,
            "fecha": fecha.isoformat(),
            "concepto": f"Pago cartera {cuenta.numero_documento} - {nombre_tercero}"[:255],
            "referencia": (referencia or cuenta.numero_documento)[:100],
            "proveedor_id": cuenta.proveedor_id,
            "confirmar": True,
            "lineas": [
                {
                    "cuenta_id": cuentas[codigo_contrapartida].id,
                    "descripcion": f"Cancelación CxP {cuenta.numero_documento}",
                    "debe": monto_str,
                    "haber": "0.00",
                },
                {
                    "cuenta_id": cuentas[codigo_liquidez].id,
                    "descripcion": f"Pago {cuenta.numero_documento}",
                    "debe": "0.00",
                    "haber": monto_str,
                },
            ],
        }

    try:
        return crear_comprobante(datos_comp, usuario)
    except ErrorValidacionComprobante as exc:
        raise ErrorValidacionCartera(exc.errores, exc.mensaje) from exc


def registrar_movimiento_cartera(
    cuenta_id: int, datos: dict, usuario, *, generar_comprobante: bool = True
) -> MovimientoCartera:
    """Registra un cobro o pago sobre una cuenta de cartera con bloqueo de fila."""
    if not isinstance(datos, dict):
        raise ErrorValidacionCartera({"general": ["El cuerpo JSON no es válido."]})

    errores: dict[str, list[str]] = {}
    fecha, err_fecha = _parsear_fecha(datos.get("fecha"), "fecha")
    if err_fecha:
        errores["fecha"] = [err_fecha]

    monto, err_monto = _parsear_monto_positivo(datos.get("monto"), "monto")
    if err_monto:
        errores["monto"] = [err_monto]

    metodo_pago = str(datos.get("metodo_pago") or MetodoPagoChoices.EFECTIVO).strip()
    if metodo_pago not in MetodoPagoChoices.values:
        errores["metodo_pago"] = ["Selecciona un método de pago válido."]

    referencia = str(datos.get("referencia") or "").strip()
    if len(referencia) > 80:
        errores["referencia"] = ["La referencia no debe exceder 80 caracteres."]

    observacion = str(datos.get("observacion") or "").strip()
    if len(observacion) > 255:
        errores["observacion"] = ["La observación no debe exceder 255 caracteres."]

    if errores:
        raise ErrorValidacionCartera(errores)

    with transaction.atomic():
        cuenta = (
            CuentaCartera.objects.select_for_update(of=("self",))
            .select_related("cliente", "proveedor")
            .filter(pk=cuenta_id)
            .first()
        )
        if cuenta is None:
            raise ErrorValidacionCartera(
                {"cuenta": ["La cuenta de cartera no existe."]},
                "No se encontró la cuenta solicitada.",
            )
        if cuenta.estado == EstadoCarteraChoices.ANULADA:
            raise ErrorValidacionCartera(
                {"estado": ["No puedes registrar movimientos en una cuenta anulada."]},
                "La cuenta está anulada.",
            )
        if cuenta.estado == EstadoCarteraChoices.PAGADA or cuenta.saldo_pendiente <= CERO:
            raise ErrorValidacionCartera(
                {"estado": ["La cuenta ya se encuentra totalmente pagada."]},
                "La cuenta ya está saldada.",
            )
        if monto > cuenta.saldo_pendiente:
            raise ErrorValidacionCartera(
                {
                    "monto": [
                        f"El monto excede el saldo pendiente (Bs {cuenta.saldo_pendiente:.2f})."
                    ]
                },
                "El importe supera el saldo pendiente.",
            )

        comprobante = None
        if generar_comprobante:
            comprobante = _generar_comprobante_movimiento(
                cuenta, fecha, monto, metodo_pago, referencia, usuario
            )

        movimiento = MovimientoCartera.objects.create(
            cuenta=cuenta,
            fecha=fecha,
            monto=monto,
            metodo_pago=metodo_pago,
            referencia=referencia,
            observacion=observacion,
            comprobante=comprobante,
            registrado_por=usuario,
        )
        cuenta.monto_pagado = (cuenta.monto_pagado + monto).quantize(Decimal("0.01"))
        cuenta.saldo_pendiente = (cuenta.monto_total - cuenta.monto_pagado).quantize(
            Decimal("0.01")
        )
        cuenta.estado = (
            EstadoCarteraChoices.PAGADA
            if cuenta.saldo_pendiente == CERO
            else EstadoCarteraChoices.PARCIAL
        )
        cuenta.save(update_fields=["monto_pagado", "saldo_pendiente", "estado", "modificado"])
        return movimiento


def anular_cuenta_cartera(cuenta_id: int, usuario) -> CuentaCartera:
    """Anula una cuenta de cartera sin pagos registrados."""
    with transaction.atomic():
        cuenta = CuentaCartera.objects.select_for_update().filter(pk=cuenta_id).first()
        if cuenta is None:
            raise ErrorValidacionCartera(
                {"cuenta": ["La cuenta de cartera no existe."]},
                "No se encontró la cuenta solicitada.",
            )
        if cuenta.estado == EstadoCarteraChoices.ANULADA:
            raise ErrorValidacionCartera(
                {"estado": ["La cuenta ya está anulada."]},
                "La cuenta ya se encuentra anulada.",
            )
        if cuenta.monto_pagado > CERO or cuenta.movimientos.exists():
            raise ErrorValidacionCartera(
                {"estado": ["No se puede anular una cuenta con cobros o pagos registrados."]},
                "No se puede anular una cuenta con movimientos.",
            )
        cuenta.estado = EstadoCarteraChoices.ANULADA
        cuenta.save(update_fields=["estado", "modificado"])
        return cuenta
