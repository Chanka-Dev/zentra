from calendar import monthrange
from datetime import date
from decimal import ROUND_HALF_UP, Decimal

from django.contrib.auth import get_user_model
from django.db.models import Sum
from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.http import require_GET

from comprobantes.models import ComprobanteLinea, EstadoComprobanteChoices
from core.mixins import rol_requerido
from cuentas.models import NaturalezaCuentaChoices, TipoCuentaChoices

Usuario = get_user_model()
ROLES_LECTURA = (Usuario.Rol.ADMIN, Usuario.Rol.CONTADOR, Usuario.Rol.CONSULTA)
CERO = Decimal("0.00")


def _fecha_periodo(valor, campo):
    try:
        fecha = date.fromisoformat(valor)
    except (TypeError, ValueError):
        return None, f"El campo {campo} debe tener el formato YYYY-MM-DD."

    if fecha.isoformat() != valor:
        return None, f"El campo {campo} debe tener el formato YYYY-MM-DD."
    return fecha, None


def _error_periodo(fecha_desde, error_desde, fecha_hasta, error_hasta):
    errores = {}
    if error_desde:
        errores["fecha_desde"] = [error_desde]
    if error_hasta:
        errores["fecha_hasta"] = [error_hasta]
    if errores:
        return JsonResponse(
            {"ok": False, "errores": errores, "mensaje": "Revisa el periodo solicitado."},
            status=400,
        )
    if fecha_desde > fecha_hasta:
        return JsonResponse(
            {
                "ok": False,
                "errores": {
                    "periodo": ["La fecha desde no puede ser posterior a la fecha hasta."]
                },
                "mensaje": "El periodo solicitado no es válido.",
            },
            status=400,
        )
    return None


def _resumen_cuentas(fecha_hasta, fecha_desde=None):
    lineas = ComprobanteLinea.objects.filter(
        comprobante__estado=EstadoComprobanteChoices.CONFIRMADO,
        comprobante__fecha__lte=fecha_hasta,
        cuenta__acepta_movimientos=True,
    )
    if fecha_desde is not None:
        lineas = lineas.filter(comprobante__fecha__gte=fecha_desde)
    return (
        lineas.values(
            "cuenta_id",
            "cuenta__codigo",
            "cuenta__nombre",
            "cuenta__tipo_cuenta",
            "cuenta__naturaleza",
        )
        .annotate(total_debe=Sum("debe"), total_haber=Sum("haber"))
        .order_by("cuenta__codigo")
    )


def _monto_normal(total_debe, total_haber, naturaleza):
    if naturaleza == NaturalezaCuentaChoices.ACREEDORA:
        return total_haber - total_debe
    return total_debe - total_haber


def _serializar_cuenta(resumen, campo_monto, monto):
    return {
        "cuenta_id": resumen["cuenta_id"],
        "codigo": resumen["cuenta__codigo"],
        "nombre": resumen["cuenta__nombre"],
        campo_monto: f"{monto:.2f}",
    }


def _serializar_saldos(resumenes, tipos, campo_monto):
    filas = []
    total = CERO
    for resumen in resumenes:
        if resumen["cuenta__tipo_cuenta"] not in tipos:
            continue
        monto = _monto_normal(
            resumen["total_debe"] or CERO,
            resumen["total_haber"] or CERO,
            resumen["cuenta__naturaleza"],
        )
        if monto == CERO:
            continue
        filas.append(_serializar_cuenta(resumen, campo_monto, monto))
        total += monto
    return {"data": filas, "total": f"{total:.2f}"}, total


@require_GET
@rol_requerido(*ROLES_LECTURA)
def balance_general_json(request):
    hoy = timezone.localdate()
    valor_fecha = request.GET.get("fecha", hoy.isoformat())
    fecha_corte, error_fecha = _fecha_periodo(valor_fecha, "fecha")
    if error_fecha:
        return JsonResponse(
            {
                "ok": False,
                "errores": {"fecha": [error_fecha]},
                "mensaje": "Revisa la fecha de corte.",
            },
            status=400,
        )

    resumenes = list(_resumen_cuentas(fecha_corte))
    activo, total_activo = _serializar_saldos(
        resumenes, {TipoCuentaChoices.ACTIVO}, "saldo"
    )
    pasivo, total_pasivo = _serializar_saldos(
        resumenes, {TipoCuentaChoices.PASIVO}, "saldo"
    )
    patrimonio, total_patrimonio = _serializar_saldos(
        resumenes, {TipoCuentaChoices.PATRIMONIO}, "saldo"
    )
    ingresos, total_ingresos = _serializar_saldos(
        resumenes, {TipoCuentaChoices.INGRESO}, "saldo"
    )
    gastos, total_gastos = _serializar_saldos(
        resumenes, {TipoCuentaChoices.GASTO}, "saldo"
    )
    resultado = total_ingresos - total_gastos
    pasivo_mas_patrimonio = total_pasivo + total_patrimonio + resultado

    return JsonResponse(
        {
            "ok": True,
            "fecha_corte": fecha_corte.isoformat(),
            "activo": activo,
            "pasivo": pasivo,
            "patrimonio": patrimonio,
            "resultado_ejercicio": f"{resultado:.2f}",
            "total_pasivo_mas_patrimonio_y_resultado": f"{pasivo_mas_patrimonio:.2f}",
            "balance_verificacion": abs(total_activo - pasivo_mas_patrimonio)
            < Decimal("0.01"),
            "mensaje": "",
        }
    )


@require_GET
@rol_requerido(*ROLES_LECTURA)
def estado_resultados_json(request):
    hoy = timezone.localdate()
    inicio_mes = hoy.replace(day=1)
    fin_mes = hoy.replace(day=monthrange(hoy.year, hoy.month)[1])
    valor_desde = request.GET.get("fecha_desde", inicio_mes.isoformat())
    valor_hasta = request.GET.get("fecha_hasta", fin_mes.isoformat())
    fecha_desde, error_desde = _fecha_periodo(valor_desde, "fecha_desde")
    fecha_hasta, error_hasta = _fecha_periodo(valor_hasta, "fecha_hasta")
    respuesta_error = _error_periodo(
        fecha_desde, error_desde, fecha_hasta, error_hasta
    )
    if respuesta_error:
        return respuesta_error

    resumenes = list(_resumen_cuentas(fecha_hasta, fecha_desde))
    ingresos, total_ingresos = _serializar_saldos(
        resumenes, {TipoCuentaChoices.INGRESO}, "monto"
    )
    gastos, total_gastos = _serializar_saldos(
        resumenes, {TipoCuentaChoices.GASTO}, "monto"
    )
    utilidad_antes_impuestos = total_ingresos - total_gastos
    iue = (max(utilidad_antes_impuestos, CERO) * Decimal("0.25")).quantize(
        CERO, rounding=ROUND_HALF_UP
    )
    utilidad_neta = utilidad_antes_impuestos - iue

    return JsonResponse(
        {
            "ok": True,
            "periodo": {
                "fecha_desde": fecha_desde.isoformat(),
                "fecha_hasta": fecha_hasta.isoformat(),
            },
            "ingresos": ingresos,
            "gastos": gastos,
            "utilidad_antes_impuestos": f"{utilidad_antes_impuestos:.2f}",
            "iue": f"{iue:.2f}",
            "utilidad_neta": f"{utilidad_neta:.2f}",
            "mensaje": "",
        }
    )
