from calendar import monthrange
from datetime import date
from decimal import ROUND_HALF_UP, Decimal

from django.contrib.auth import get_user_model
from django.db.models import Count, Q, Sum
from django.db.models.functions import TruncMonth
from django.http import JsonResponse
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_GET
from django.views.generic import TemplateView

from comprobantes.models import (
    Comprobante,
    ComprobanteLinea,
    EstadoComprobanteChoices,
    TipoComprobanteChoices,
)
from core.mixins import RolRequeridoMixin, rol_requerido
from cuentas.models import NaturalezaCuentaChoices, PlanCuenta, TipoCuentaChoices
from operaciones.models import (
    Compra,
    EstadoCompraChoices,
    EstadoVentaChoices,
    Venta,
)

Usuario = get_user_model()
ROLES_LECTURA = (Usuario.Rol.ADMIN, Usuario.Rol.CONTADOR, Usuario.Rol.CONSULTA)
CERO = Decimal("0.00")
MESES_ES = (
    (1, "Enero"),
    (2, "Febrero"),
    (3, "Marzo"),
    (4, "Abril"),
    (5, "Mayo"),
    (6, "Junio"),
    (7, "Julio"),
    (8, "Agosto"),
    (9, "Septiembre"),
    (10, "Octubre"),
    (11, "Noviembre"),
    (12, "Diciembre"),
)
NATURALEZA_GRUPO = {
    TipoCuentaChoices.ACTIVO: NaturalezaCuentaChoices.DEUDORA,
    TipoCuentaChoices.GASTO: NaturalezaCuentaChoices.DEUDORA,
    TipoCuentaChoices.PASIVO: NaturalezaCuentaChoices.ACREEDORA,
    TipoCuentaChoices.PATRIMONIO: NaturalezaCuentaChoices.ACREEDORA,
    TipoCuentaChoices.INGRESO: NaturalezaCuentaChoices.ACREEDORA,
}


class ReporteView(RolRequeridoMixin, TemplateView):
    roles_permitidos = ROLES_LECTURA
    api_url_name = ""
    template_name = ""

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        contexto["url_api"] = reverse(f"reportes:{self.api_url_name}")
        if self.api_url_name == "movimientos_cuenta_json":
            contexto["url_cuentas"] = reverse("comprobantes:cuentas_json")
        if self.api_url_name in ("iva_json", "it_json"):
            hoy = timezone.localdate()
            contexto["meses"] = MESES_ES
            contexto["anios"] = [str(anio) for anio in range(hoy.year, hoy.year - 6, -1)]
            contexto["mes_actual"] = hoy.month
            contexto["anio_actual"] = str(hoy.year)
        return contexto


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


def _rango_fechas_mes(request):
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
    return fecha_desde, fecha_hasta, respuesta_error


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
        .annotate(
            movimientos=Count("id"),
            total_debe=Sum("debe"),
            total_haber=Sum("haber"),
        )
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
        naturaleza_grupo = NATURALEZA_GRUPO.get(
            resumen["cuenta__tipo_cuenta"], resumen["cuenta__naturaleza"]
        )
        monto = _monto_normal(
            resumen["total_debe"] or CERO,
            resumen["total_haber"] or CERO,
            naturaleza_grupo,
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
            "total_ingresos": f"{total_ingresos:.2f}",
            "total_gastos": f"{total_gastos:.2f}",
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
    fecha_desde, fecha_hasta, respuesta_error = _rango_fechas_mes(request)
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


@require_GET
@rol_requerido(*ROLES_LECTURA)
def reporte_comprobantes_json(request):
    fecha_desde, fecha_hasta, respuesta_error = _rango_fechas_mes(request)
    if respuesta_error:
        return respuesta_error

    tipo = request.GET.get("tipo", "").strip()
    estado = request.GET.get("estado", "").strip()
    busqueda = request.GET.get("q", "").strip()

    errores = {}
    if tipo and tipo not in TipoComprobanteChoices.values:
        errores["tipo"] = ["El tipo de comprobante indicado no es válido."]
    if estado and estado not in EstadoComprobanteChoices.values:
        errores["estado"] = ["El estado de comprobante indicado no es válido."]
    if errores:
        return JsonResponse(
            {"ok": False, "errores": errores, "mensaje": "Revisa los filtros indicados."},
            status=400,
        )

    queryset = Comprobante.objects.filter(
        fecha__gte=fecha_desde,
        fecha__lte=fecha_hasta,
    ).order_by("fecha", "id")

    if tipo:
        queryset = queryset.filter(tipo=tipo)
    if estado:
        queryset = queryset.filter(estado=estado)
    if busqueda:
        queryset = queryset.filter(
            Q(numero__icontains=busqueda)
            | Q(concepto__icontains=busqueda)
            | Q(referencia__icontains=busqueda)
        )

    filas = []
    total_debe = CERO
    total_haber = CERO
    conteos_estado = {
        EstadoComprobanteChoices.CONFIRMADO: 0,
        EstadoComprobanteChoices.BORRADOR: 0,
        EstadoComprobanteChoices.ANULADO: 0,
    }

    for comp in queryset:
        filas.append(
            {
                "id": comp.id,
                "numero": comp.numero,
                "fecha": comp.fecha.isoformat(),
                "tipo": comp.tipo,
                "tipo_display": comp.get_tipo_display(),
                "concepto": comp.concepto,
                "referencia": comp.referencia,
                "estado": comp.estado,
                "estado_display": comp.get_estado_display(),
                "total_debe": f"{comp.total_debe:.2f}",
                "total_haber": f"{comp.total_haber:.2f}",
            }
        )
        if estado or comp.estado == EstadoComprobanteChoices.CONFIRMADO:
            total_debe += comp.total_debe
            total_haber += comp.total_haber
        if comp.estado in conteos_estado:
            conteos_estado[comp.estado] += 1

    return JsonResponse(
        {
            "ok": True,
            "periodo": {
                "fecha_desde": fecha_desde.isoformat(),
                "fecha_hasta": fecha_hasta.isoformat(),
            },
            "filtros": {"tipo": tipo, "estado": estado, "q": busqueda},
            "data": filas,
            "totales": {
                "comprobantes": len(filas),
                "confirmados": conteos_estado[EstadoComprobanteChoices.CONFIRMADO],
                "borradores": conteos_estado[EstadoComprobanteChoices.BORRADOR],
                "anulados": conteos_estado[EstadoComprobanteChoices.ANULADO],
                "total_debe": f"{total_debe:.2f}",
                "total_haber": f"{total_haber:.2f}",
            },
            "mensaje": "",
        }
    )


@require_GET
@rol_requerido(*ROLES_LECTURA)
def movimientos_cuenta_json(request):
    fecha_desde, fecha_hasta, respuesta_error = _rango_fechas_mes(request)
    if respuesta_error:
        return respuesta_error

    cuenta_raw = request.GET.get("cuenta_id", "").strip()
    if cuenta_raw:
        try:
            cuenta_id = int(cuenta_raw)
        except (TypeError, ValueError):
            cuenta_id = None

        cuenta = (
            PlanCuenta.objects.filter(pk=cuenta_id, acepta_movimientos=True).first()
            if cuenta_id is not None
            else None
        )
        if cuenta is None:
            return JsonResponse(
                {
                    "ok": False,
                    "errores": {"cuenta_id": ["Selecciona una cuenta de detalle válida."]},
                    "mensaje": "La cuenta solicitada no es válida.",
                },
                status=400,
            )

        lineas_confirmadas = ComprobanteLinea.objects.filter(
            cuenta=cuenta,
            comprobante__estado=EstadoComprobanteChoices.CONFIRMADO,
        )
        previo = lineas_confirmadas.filter(comprobante__fecha__lt=fecha_desde).aggregate(
            total_debe=Sum("debe"),
            total_haber=Sum("haber"),
        )
        saldo = _monto_normal(
            previo["total_debe"] or CERO,
            previo["total_haber"] or CERO,
            cuenta.naturaleza,
        )
        saldo_anterior = saldo

        lineas = (
            lineas_confirmadas.filter(
                comprobante__fecha__gte=fecha_desde,
                comprobante__fecha__lte=fecha_hasta,
            )
            .select_related("comprobante")
            .order_by("comprobante__fecha", "comprobante_id", "orden", "id")
        )

        filas = []
        total_debe = CERO
        total_haber = CERO
        for linea in lineas:
            saldo += _monto_normal(linea.debe, linea.haber, cuenta.naturaleza)
            total_debe += linea.debe
            total_haber += linea.haber
            filas.append(
                {
                    "id": linea.id,
                    "comprobante_id": linea.comprobante_id,
                    "numero": linea.comprobante.numero,
                    "fecha": linea.comprobante.fecha.isoformat(),
                    "tipo": linea.comprobante.tipo,
                    "concepto": linea.comprobante.concepto,
                    "descripcion": linea.descripcion,
                    "debe": f"{linea.debe:.2f}",
                    "haber": f"{linea.haber:.2f}",
                    "saldo": f"{saldo:.2f}",
                }
            )

        return JsonResponse(
            {
                "ok": True,
                "modo": "detalle",
                "periodo": {
                    "fecha_desde": fecha_desde.isoformat(),
                    "fecha_hasta": fecha_hasta.isoformat(),
                },
                "cuenta": {
                    "id": cuenta.id,
                    "codigo": cuenta.codigo,
                    "nombre": cuenta.nombre,
                    "naturaleza": cuenta.naturaleza,
                },
                "saldo_anterior": f"{saldo_anterior:.2f}",
                "data": filas,
                "totales": {
                    "movimientos": len(filas),
                    "total_debe": f"{total_debe:.2f}",
                    "total_haber": f"{total_haber:.2f}",
                    "saldo_final": f"{saldo:.2f}",
                },
                "mensaje": "",
            }
        )

    resumenes = list(_resumen_cuentas(fecha_hasta, fecha_desde))
    filas = []
    total_movimientos = 0
    total_debe = CERO
    total_haber = CERO
    for resumen in resumenes:
        debe = resumen["total_debe"] or CERO
        haber = resumen["total_haber"] or CERO
        saldo_periodo = _monto_normal(debe, haber, resumen["cuenta__naturaleza"])
        filas.append(
            {
                "cuenta_id": resumen["cuenta_id"],
                "codigo": resumen["cuenta__codigo"],
                "nombre": resumen["cuenta__nombre"],
                "tipo_cuenta": resumen["cuenta__tipo_cuenta"],
                "naturaleza": resumen["cuenta__naturaleza"],
                "movimientos": resumen["movimientos"],
                "total_debe": f"{debe:.2f}",
                "total_haber": f"{haber:.2f}",
                "saldo_periodo": f"{saldo_periodo:.2f}",
            }
        )
        total_movimientos += resumen["movimientos"]
        total_debe += debe
        total_haber += haber

    return JsonResponse(
        {
            "ok": True,
            "modo": "resumen",
            "periodo": {
                "fecha_desde": fecha_desde.isoformat(),
                "fecha_hasta": fecha_hasta.isoformat(),
            },
            "data": filas,
            "totales": {
                "cuentas": len(filas),
                "movimientos": total_movimientos,
                "total_debe": f"{total_debe:.2f}",
                "total_haber": f"{total_haber:.2f}",
            },
            "mensaje": "",
        }
    )


@require_GET
@rol_requerido(*ROLES_LECTURA)
def resumen_ingresos_gastos_json(request):
    fecha_desde, fecha_hasta, respuesta_error = _rango_fechas_mes(request)
    if respuesta_error:
        return respuesta_error

    resumenes = list(_resumen_cuentas(fecha_hasta, fecha_desde))
    ingresos, total_ingresos = _serializar_saldos(
        resumenes, {TipoCuentaChoices.INGRESO}, "monto"
    )
    gastos, total_gastos = _serializar_saldos(
        resumenes, {TipoCuentaChoices.GASTO}, "monto"
    )

    mensuales_qs = (
        ComprobanteLinea.objects.filter(
            comprobante__estado=EstadoComprobanteChoices.CONFIRMADO,
            comprobante__fecha__gte=fecha_desde,
            comprobante__fecha__lte=fecha_hasta,
            cuenta__acepta_movimientos=True,
            cuenta__tipo_cuenta__in=[TipoCuentaChoices.INGRESO, TipoCuentaChoices.GASTO],
        )
        .annotate(mes=TruncMonth("comprobante__fecha"))
        .values("mes", "cuenta__tipo_cuenta", "cuenta__naturaleza")
        .annotate(total_debe=Sum("debe"), total_haber=Sum("haber"))
        .order_by("mes")
    )

    por_mes = {}
    for item in mensuales_qs:
        clave_mes = item["mes"].strftime("%Y-%m")
        if clave_mes not in por_mes:
            por_mes[clave_mes] = {"mes": clave_mes, "ingresos": CERO, "gastos": CERO}
        naturaleza_grupo = NATURALEZA_GRUPO.get(
            item["cuenta__tipo_cuenta"], item["cuenta__naturaleza"]
        )
        monto = _monto_normal(
            item["total_debe"] or CERO,
            item["total_haber"] or CERO,
            naturaleza_grupo,
        )
        if item["cuenta__tipo_cuenta"] == TipoCuentaChoices.INGRESO:
            por_mes[clave_mes]["ingresos"] += monto
        else:
            por_mes[clave_mes]["gastos"] += monto

    serie_mensual = [
        {
            "mes": bucket["mes"],
            "ingresos": f"{bucket['ingresos']:.2f}",
            "gastos": f"{bucket['gastos']:.2f}",
            "neto": f"{(bucket['ingresos'] - bucket['gastos']):.2f}",
        }
        for bucket in por_mes.values()
    ]

    resultado_neto = total_ingresos - total_gastos
    return JsonResponse(
        {
            "ok": True,
            "periodo": {
                "fecha_desde": fecha_desde.isoformat(),
                "fecha_hasta": fecha_hasta.isoformat(),
            },
            "ingresos": ingresos,
            "gastos": gastos,
            "serie_mensual": serie_mensual,
            "totales": {
                "total_ingresos": f"{total_ingresos:.2f}",
                "total_gastos": f"{total_gastos:.2f}",
                "resultado_neto": f"{resultado_neto:.2f}",
            },
            "mensaje": "",
        }
    )


def _periodo_tributario(request):
    hoy = timezone.localdate()
    valor_mes = request.GET.get("mes")
    valor_anio = request.GET.get("anio")
    errores = {}

    if valor_mes in (None, ""):
        mes = hoy.month
    else:
        try:
            mes = int(valor_mes)
        except (TypeError, ValueError):
            mes = None
        if mes is None or mes < 1 or mes > 12:
            errores["mes"] = ["Selecciona un mes válido (1 a 12)."]

    if valor_anio in (None, ""):
        anio = hoy.year
    else:
        try:
            anio = int(valor_anio)
        except (TypeError, ValueError):
            anio = None
        if anio is None or anio < 2000 or anio > 2100:
            errores["anio"] = ["Selecciona un año válido (2000 a 2100)."]

    if errores:
        return None, None, None, None, JsonResponse(
            {
                "ok": False,
                "errores": errores,
                "mensaje": "Revisa el periodo tributario seleccionado.",
            },
            status=400,
        )

    ultimo_dia = monthrange(anio, mes)[1]
    fecha_desde = date(anio, mes, 1)
    fecha_hasta = date(anio, mes, ultimo_dia)
    return mes, anio, fecha_desde, fecha_hasta, None


@require_GET
@rol_requerido(*ROLES_LECTURA)
def reporte_iva_json(request):
    mes, anio, fecha_desde, fecha_hasta, respuesta_error = _periodo_tributario(request)
    if respuesta_error:
        return respuesta_error

    ventas_qs = (
        Venta.objects.filter(
            estado=EstadoVentaChoices.COMPLETADA,
            con_factura=True,
            fecha__gte=fecha_desde,
            fecha__lte=fecha_hasta,
        )
        .select_related("cliente", "comprobante")
        .order_by("fecha", "id")
    )
    compras_qs = (
        Compra.objects.filter(
            estado=EstadoCompraChoices.RECIBIDA,
            con_factura=True,
            fecha__gte=fecha_desde,
            fecha__lte=fecha_hasta,
        )
        .select_related("proveedor", "comprobante")
        .order_by("fecha", "id")
    )

    ventas_data = []
    total_debito = CERO
    total_ventas = CERO
    for venta in ventas_qs:
        total_debito += venta.debito_fiscal_iva
        total_ventas += venta.total
        ventas_data.append(
            {
                "id": venta.id,
                "numero": venta.numero,
                "fecha": venta.fecha.isoformat(),
                "fecha_display": venta.fecha.strftime("%d/%m/%Y"),
                "cliente": venta.cliente.nombre if venta.cliente else "Consumidor final",
                "comprobante_numero": venta.comprobante.numero if venta.comprobante else "",
                "subtotal_neto": f"{venta.subtotal_neto:.2f}",
                "total": f"{venta.total:.2f}",
                "iva": f"{venta.debito_fiscal_iva:.2f}",
            }
        )

    compras_data = []
    total_credito = CERO
    total_compras = CERO
    for compra in compras_qs:
        total_credito += compra.credito_fiscal_iva
        total_compras += compra.total
        compras_data.append(
            {
                "id": compra.id,
                "numero": compra.numero,
                "numero_factura": compra.numero_factura or compra.numero,
                "fecha": compra.fecha.isoformat(),
                "fecha_display": compra.fecha.strftime("%d/%m/%Y"),
                "proveedor": compra.proveedor.nombre if compra.proveedor else "",
                "comprobante_numero": compra.comprobante.numero if compra.comprobante else "",
                "subtotal_neto": f"{compra.subtotal_neto:.2f}",
                "total": f"{compra.total:.2f}",
                "credito_fiscal": f"{compra.credito_fiscal_iva:.2f}",
            }
        )

    saldo_iva = total_debito - total_credito
    tipo_saldo = "a_pagar" if saldo_iva >= CERO else "a_favor"
    return JsonResponse(
        {
            "ok": True,
            "periodo": {
                "mes": mes,
                "anio": anio,
                "fecha_desde": fecha_desde.isoformat(),
                "fecha_hasta": fecha_hasta.isoformat(),
            },
            "debito_fiscal": {
                "data": ventas_data,
                "total": f"{total_debito:.2f}",
                "total_ventas": f"{total_ventas:.2f}",
            },
            "credito_fiscal": {
                "data": compras_data,
                "total": f"{total_credito:.2f}",
                "total_compras": f"{total_compras:.2f}",
            },
            "saldo_iva": f"{saldo_iva:.2f}",
            "saldo_iva_absoluto": f"{abs(saldo_iva):.2f}",
            "tipo_saldo": tipo_saldo,
            "mensaje": "",
        }
    )


@require_GET
@rol_requerido(*ROLES_LECTURA)
def reporte_it_json(request):
    mes, anio, fecha_desde, fecha_hasta, respuesta_error = _periodo_tributario(request)
    if respuesta_error:
        return respuesta_error

    ventas_qs = (
        Venta.objects.filter(
            estado=EstadoVentaChoices.COMPLETADA,
            con_factura=True,
            fecha__gte=fecha_desde,
            fecha__lte=fecha_hasta,
        )
        .select_related("cliente", "comprobante")
        .order_by("fecha", "id")
    )

    ventas_data = []
    total_base = CERO
    it_acumulado = CERO
    for venta in ventas_qs:
        total_base += venta.total
        it_acumulado += venta.impuesto_it
        ventas_data.append(
            {
                "id": venta.id,
                "numero": venta.numero,
                "fecha": venta.fecha.isoformat(),
                "fecha_display": venta.fecha.strftime("%d/%m/%Y"),
                "cliente": venta.cliente.nombre if venta.cliente else "Consumidor final",
                "comprobante_numero": venta.comprobante.numero if venta.comprobante else "",
                "base_imponible": f"{venta.total:.2f}",
                "it": f"{venta.impuesto_it:.2f}",
            }
        )

    return JsonResponse(
        {
            "ok": True,
            "periodo": {
                "mes": mes,
                "anio": anio,
                "fecha_desde": fecha_desde.isoformat(),
                "fecha_hasta": fecha_hasta.isoformat(),
            },
            "data": ventas_data,
            "totales": {
                "transacciones": len(ventas_data),
                "base_imponible": f"{total_base:.2f}",
                "it_acumulado": f"{it_acumulado:.2f}",
            },
            "mensaje": "",
        }
    )
