from datetime import date
from decimal import Decimal, InvalidOperation

from django.db import transaction
from django.utils import timezone

from cartera.models import Cliente, Proveedor
from cuentas.models import PlanCuenta

from .models import (
    PREFIJOS_TIPO,
    Comprobante,
    ComprobanteLinea,
    EstadoComprobanteChoices,
    TipoComprobanteChoices,
)

CERO = Decimal("0.00")
MAX_IMPORTE = Decimal("999999999999.99")


class ErrorValidacionComprobante(Exception):
    """Error de negocio o validación al operar sobre comprobantes contables."""

    def __init__(self, errores, mensaje="Revisa los datos del comprobante.", status=422):
        super().__init__(mensaje)
        self.errores = errores
        self.mensaje = mensaje
        self.status = status


def _parsear_importe(valor, campo):
    """Convierte un valor a Decimal con exactamente 2 decimales, sin aceptar floats inseguros."""
    if isinstance(valor, bool):
        raise ValueError(f"El campo {campo} debe ser numérico.")

    if valor is None or valor == "":
        return CERO

    if isinstance(valor, (int, str)):
        texto = str(valor).strip()
        if not texto:
            return CERO
        try:
            numero = Decimal(texto)
        except InvalidOperation as exc:
            raise ValueError(f"El campo {campo} no tiene un formato numérico válido.") from exc
    elif isinstance(valor, (Decimal, float)):
        try:
            numero = Decimal(str(valor))
        except InvalidOperation as exc:
            raise ValueError(f"El campo {campo} no tiene un formato numérico válido.") from exc
    else:
        raise ValueError(f"El campo {campo} debe ser numérico.")

    if not numero.is_finite():
        raise ValueError(f"El campo {campo} debe ser un número finito.")
    if numero < CERO:
        raise ValueError(f"El campo {campo} no puede ser negativo.")
    if numero > MAX_IMPORTE:
        raise ValueError(f"El campo {campo} supera el importe máximo permitido.")

    exponente = numero.as_tuple().exponent
    if isinstance(exponente, int) and exponente < -2:
        raise ValueError(f"El campo {campo} admite como máximo 2 decimales.")

    return numero.quantize(CERO)


def _parsear_fecha(valor):
    if isinstance(valor, date):
        return valor
    if not isinstance(valor, str) or not valor.strip():
        raise ErrorValidacionComprobante(
            {"fecha": ["La fecha es obligatoria en formato YYYY-MM-DD."]},
            "Revisa la fecha del comprobante.",
        )
    try:
        return date.fromisoformat(valor.strip())
    except ValueError as exc:
        raise ErrorValidacionComprobante(
            {"fecha": ["La fecha debe tener el formato YYYY-MM-DD."]},
            "Revisa la fecha del comprobante.",
        ) from exc


def _parsear_entero_positivo(valor):
    if isinstance(valor, bool):
        return None
    if isinstance(valor, int):
        return valor if valor > 0 else None
    if isinstance(valor, str) and valor.strip().isdigit():
        parsed = int(valor.strip())
        return parsed if parsed > 0 else None
    return None


def _formatear_numero(tipo: str, gestion: int, correlativo: int) -> str:
    prefijo = PREFIJOS_TIPO[tipo]
    return f"{prefijo}-{gestion}-{correlativo:05d}"


def siguiente_numero(tipo: str, gestion: int) -> tuple[int, str]:
    """Calcula el siguiente correlativo y código único para un tipo y gestión."""
    ultimo = (
        Comprobante.objects.select_for_update()
        .filter(tipo=tipo, gestion=gestion)
        .order_by("-correlativo")
        .first()
    )
    correlativo = (ultimo.correlativo + 1) if ultimo else 1
    return correlativo, _formatear_numero(tipo, gestion, correlativo)


def _validar_cabecera_y_lineas(datos: dict) -> dict:
    errores = {}

    tipo = datos.get("tipo", TipoComprobanteChoices.TRASPASO)
    if not isinstance(tipo, str) or tipo not in TipoComprobanteChoices.values:
        errores["tipo"] = ["Selecciona un tipo de comprobante válido."]

    fecha = None
    try:
        fecha = _parsear_fecha(datos.get("fecha"))
    except ErrorValidacionComprobante as exc:
        errores.update(exc.errores)

    concepto_raw = datos.get("concepto")
    if not isinstance(concepto_raw, str) or not concepto_raw.strip():
        errores["concepto"] = ["El concepto es obligatorio."]
    else:
        concepto = concepto_raw.strip()
        if len(concepto) > 255:
            errores["concepto"] = ["El concepto no puede exceder los 255 caracteres."]

    referencia_raw = datos.get("referencia", "")
    if referencia_raw is None:
        referencia = ""
    elif not isinstance(referencia_raw, str):
        errores["referencia"] = ["La referencia debe ser texto."]
        referencia = ""
    else:
        referencia = referencia_raw.strip()
        if len(referencia) > 100:
            errores["referencia"] = ["La referencia no puede exceder los 100 caracteres."]

    cliente_id_raw = datos.get("cliente_id")
    proveedor_id_raw = datos.get("proveedor_id")
    cliente_id = _parsear_entero_positivo(cliente_id_raw)
    proveedor_id = _parsear_entero_positivo(proveedor_id_raw)
    if cliente_id_raw not in (None, "") and cliente_id is None:
        errores["cliente_id"] = ["Selecciona un cliente válido."]
    if proveedor_id_raw not in (None, "") and proveedor_id is None:
        errores["proveedor_id"] = ["Selecciona un proveedor válido."]
    if cliente_id and proveedor_id:
        errores["tercero"] = ["Un comprobante solo puede asociarse a un cliente o proveedor."]

    lineas_raw = datos.get("lineas")
    if not isinstance(lineas_raw, list) or len(lineas_raw) < 2:
        errores["lineas"] = ["Un comprobante requiere al menos 2 líneas de detalle."]

    if errores:
        raise ErrorValidacionComprobante(errores)

    cliente = Cliente.objects.filter(pk=cliente_id).first() if cliente_id else None
    proveedor = Proveedor.objects.filter(pk=proveedor_id).first() if proveedor_id else None
    if cliente_id and cliente is None:
        errores["cliente_id"] = ["El cliente seleccionado no existe."]
    if proveedor_id and proveedor is None:
        errores["proveedor_id"] = ["El proveedor seleccionado no existe."]
    if errores:
        raise ErrorValidacionComprobante(errores)

    cuenta_ids = set()
    for item in lineas_raw:
        if isinstance(item, dict):
            cid = _parsear_entero_positivo(item.get("cuenta_id"))
            if cid:
                cuenta_ids.add(cid)

    cuentas_mapa = {
        c.id: c for c in PlanCuenta.objects.filter(id__in=cuenta_ids)
    }

    lineas_limpias = []
    total_debe = CERO
    total_haber = CERO

    for indice, item in enumerate(lineas_raw, start=1):
        prefijo = f"Línea {indice}"
        if not isinstance(item, dict):
            errores.setdefault("lineas", []).append(f"{prefijo}: estructura inválida.")
            continue

        cuenta_id = _parsear_entero_positivo(item.get("cuenta_id"))
        cuenta = cuentas_mapa.get(cuenta_id) if cuenta_id else None
        if cuenta is None:
            errores.setdefault("lineas", []).append(f"{prefijo}: selecciona una cuenta válida.")
        elif not cuenta.activa:
            errores.setdefault("lineas", []).append(
                f"{prefijo}: la cuenta {cuenta.codigo} está desactivada."
            )
        elif not cuenta.acepta_movimientos:
            errores.setdefault("lineas", []).append(
                f"{prefijo}: la cuenta {cuenta.codigo} es agrupadora y no acepta movimientos."
            )

        desc_raw = item.get("descripcion", "")
        if desc_raw is None:
            descripcion = ""
        elif not isinstance(desc_raw, str):
            errores.setdefault("lineas", []).append(
                f"{prefijo}: la descripción debe ser texto."
            )
            descripcion = ""
        else:
            descripcion = desc_raw.strip()
            if len(descripcion) > 255:
                errores.setdefault("lineas", []).append(
                    f"{prefijo}: la descripción excede los 255 caracteres."
                )

        debe = CERO
        haber = CERO
        monto_invalido = False
        try:
            debe = _parsear_importe(item.get("debe"), f"{prefijo} (Debe)")
        except ValueError as exc:
            errores.setdefault("lineas", []).append(str(exc))
            monto_invalido = True

        try:
            haber = _parsear_importe(item.get("haber"), f"{prefijo} (Haber)")
        except ValueError as exc:
            errores.setdefault("lineas", []).append(str(exc))
            monto_invalido = True

        if not monto_invalido:
            if debe > CERO and haber > CERO:
                errores.setdefault("lineas", []).append(
                    f"{prefijo}: no puedes registrar importe en Debe y Haber al mismo tiempo."
                )
            elif debe == CERO and haber == CERO:
                errores.setdefault("lineas", []).append(
                    f"{prefijo}: debes ingresar un importe mayor a cero en Debe o en Haber."
                )

        total_debe += debe
        total_haber += haber

        if cuenta is not None:
            lineas_limpias.append(
                {
                    "orden": indice,
                    "cuenta": cuenta,
                    "descripcion": descripcion,
                    "debe": debe,
                    "haber": haber,
                }
            )

    if errores:
        raise ErrorValidacionComprobante(errores)

    if total_debe <= CERO or total_haber <= CERO:
        raise ErrorValidacionComprobante(
            {"cuadre": ["El total de Debe y Haber debe ser mayor a cero."]},
            "El comprobante no tiene importes válidos.",
        )

    if total_debe != total_haber:
        diferencia = abs(total_debe - total_haber).quantize(CERO)
        raise ErrorValidacionComprobante(
            {
                "cuadre": [
                    f"El comprobante no cuadra: Debe ({total_debe}) difiere de Haber "
                    f"({total_haber}) por {diferencia}."
                ]
            },
            f"El comprobante no cuadra (diferencia: {diferencia}).",
        )

    return {
        "tipo": tipo,
        "fecha": fecha,
        "concepto": concepto,
        "referencia": referencia,
        "cliente": cliente,
        "proveedor": proveedor,
        "lineas": lineas_limpias,
        "total_debe": total_debe,
        "total_haber": total_haber,
        "confirmar": bool(datos.get("confirmar", False)),
    }


def _recrear_lineas(comprobante: Comprobante, lineas_limpias: list[dict]) -> None:
    comprobante.lineas.all().delete()
    ComprobanteLinea.objects.bulk_create(
        [
            ComprobanteLinea(
                comprobante=comprobante,
                orden=linea["orden"],
                cuenta=linea["cuenta"],
                descripcion=linea["descripcion"],
                debe=linea["debe"],
                haber=linea["haber"],
            )
            for linea in lineas_limpias
        ]
    )


@transaction.atomic
def crear_comprobante(datos: dict, usuario) -> Comprobante:
    """Crea un comprobante contable cuadrado en borrador o confirmado en una transacción atómica."""
    limpio = _validar_cabecera_y_lineas(datos)
    gestion = limpio["fecha"].year
    correlativo, numero = siguiente_numero(limpio["tipo"], gestion)

    ahora = timezone.now()
    estado = (
        EstadoComprobanteChoices.CONFIRMADO
        if limpio["confirmar"]
        else EstadoComprobanteChoices.BORRADOR
    )

    comprobante = Comprobante.objects.create(
        numero=numero,
        correlativo=correlativo,
        gestion=gestion,
        tipo=limpio["tipo"],
        fecha=limpio["fecha"],
        concepto=limpio["concepto"],
        referencia=limpio["referencia"],
        cliente=limpio["cliente"],
        proveedor=limpio["proveedor"],
        estado=estado,
        total_debe=limpio["total_debe"],
        total_haber=limpio["total_haber"],
        creado_por=usuario,
        confirmado_por=usuario if limpio["confirmar"] else None,
        fecha_confirmacion=ahora if limpio["confirmar"] else None,
    )
    _recrear_lineas(comprobante, limpio["lineas"])
    return Comprobante.objects.select_related(
        "creado_por", "confirmado_por", "anulado_por"
    ).prefetch_related("lineas__cuenta").get(pk=comprobante.pk)


@transaction.atomic
def actualizar_comprobante(comprobante_id: int, datos: dict, usuario) -> Comprobante:
    """Actualiza un comprobante en estado borrador manteniendo la integridad contable."""
    comprobante = Comprobante.objects.select_for_update().filter(pk=comprobante_id).first()
    if comprobante is None:
        raise ErrorValidacionComprobante(
            {}, "El comprobante solicitado no existe.", status=404
        )

    if comprobante.estado != EstadoComprobanteChoices.BORRADOR:
        raise ErrorValidacionComprobante(
            {
                "estado": [
                    f"Solo se pueden editar comprobantes en borrador "
                    f"(estado actual: {comprobante.get_estado_display()})."
                ]
            },
            "No puedes modificar un comprobante confirmado o anulado.",
        )

    limpio = _validar_cabecera_y_lineas(datos)
    nueva_gestion = limpio["fecha"].year

    if comprobante.tipo != limpio["tipo"] or comprobante.gestion != nueva_gestion:
        correlativo, numero = siguiente_numero(limpio["tipo"], nueva_gestion)
        comprobante.correlativo = correlativo
        comprobante.numero = numero
        comprobante.gestion = nueva_gestion

    comprobante.tipo = limpio["tipo"]
    comprobante.fecha = limpio["fecha"]
    comprobante.concepto = limpio["concepto"]
    comprobante.referencia = limpio["referencia"]
    comprobante.cliente = limpio["cliente"]
    comprobante.proveedor = limpio["proveedor"]
    comprobante.total_debe = limpio["total_debe"]
    comprobante.total_haber = limpio["total_haber"]

    if limpio["confirmar"]:
        comprobante.estado = EstadoComprobanteChoices.CONFIRMADO
        comprobante.confirmado_por = usuario
        comprobante.fecha_confirmacion = timezone.now()

    comprobante.save()
    _recrear_lineas(comprobante, limpio["lineas"])
    return Comprobante.objects.select_related(
        "creado_por", "confirmado_por", "anulado_por"
    ).prefetch_related("lineas__cuenta").get(pk=comprobante.pk)


@transaction.atomic
def confirmar_comprobante(comprobante_id: int, usuario) -> Comprobante:
    """Confirma un comprobante borrador revalidando sus líneas y el cuadre en el servidor."""
    comprobante = Comprobante.objects.select_for_update().filter(pk=comprobante_id).first()
    if comprobante is None:
        raise ErrorValidacionComprobante(
            {}, "El comprobante solicitado no existe.", status=404
        )

    if comprobante.estado != EstadoComprobanteChoices.BORRADOR:
        raise ErrorValidacionComprobante(
            {"estado": ["Solo se pueden confirmar comprobantes en estado borrador."]},
            "El comprobante no está en borrador.",
        )

    lineas = list(comprobante.lineas.select_related("cuenta").all())
    if len(lineas) < 2:
        raise ErrorValidacionComprobante(
            {"lineas": ["Un comprobante requiere al menos 2 líneas para confirmarse."]},
            "Faltan líneas en el comprobante.",
        )

    total_debe = CERO
    total_haber = CERO
    for linea in lineas:
        if not linea.cuenta.activa or not linea.cuenta.acepta_movimientos:
            raise ErrorValidacionComprobante(
                {
                    "lineas": [
                        f"La cuenta {linea.cuenta.codigo} ya no está activa "
                        "o no admite movimientos."
                    ]
                },
                "Hay cuentas inválidas en el comprobante.",
            )
        total_debe += linea.debe
        total_haber += linea.haber

    if total_debe <= CERO or total_debe != total_haber:
        raise ErrorValidacionComprobante(
            {
                "cuadre": [
                    f"El comprobante no cuadra (Debe: {total_debe}, Haber: {total_haber})."
                ]
            },
            "El comprobante no cumple Debe = Haber.",
        )

    comprobante.total_debe = total_debe
    comprobante.total_haber = total_haber
    comprobante.estado = EstadoComprobanteChoices.CONFIRMADO
    comprobante.confirmado_por = usuario
    comprobante.fecha_confirmacion = timezone.now()
    comprobante.save(
        update_fields=[
            "total_debe",
            "total_haber",
            "estado",
            "confirmado_por",
            "fecha_confirmacion",
            "modificado",
        ]
    )

    return Comprobante.objects.select_related(
        "creado_por", "confirmado_por", "anulado_por"
    ).prefetch_related("lineas__cuenta").get(pk=comprobante.pk)


@transaction.atomic
def anular_comprobante(comprobante_id: int, motivo: str, usuario) -> Comprobante:
    """Anula un comprobante conservando su registro contable e historial."""
    comprobante = Comprobante.objects.select_for_update().filter(pk=comprobante_id).first()
    if comprobante is None:
        raise ErrorValidacionComprobante(
            {}, "El comprobante solicitado no existe.", status=404
        )

    if comprobante.estado == EstadoComprobanteChoices.ANULADO:
        raise ErrorValidacionComprobante(
            {"estado": ["El comprobante ya se encuentra anulado."]},
            "El comprobante ya fue anulado anteriormente.",
        )

    if not isinstance(motivo, str) or not motivo.strip():
        raise ErrorValidacionComprobante(
            {"motivo": ["Debes indicar el motivo de la anulación."]},
            "Falta el motivo de anulación.",
        )

    motivo_limpio = motivo.strip()
    if len(motivo_limpio) > 255:
        raise ErrorValidacionComprobante(
            {"motivo": ["El motivo de anulación no puede exceder los 255 caracteres."]},
            "Motivo de anulación demasiado largo.",
        )

    comprobante.estado = EstadoComprobanteChoices.ANULADO
    comprobante.anulado_por = usuario
    comprobante.fecha_anulacion = timezone.now()
    comprobante.motivo_anulacion = motivo_limpio
    comprobante.save(
        update_fields=[
            "estado",
            "anulado_por",
            "fecha_anulacion",
            "motivo_anulacion",
            "modificado",
        ]
    )

    return Comprobante.objects.select_related(
        "creado_por", "confirmado_por", "anulado_por"
    ).prefetch_related("lineas__cuenta").get(pk=comprobante.pk)
