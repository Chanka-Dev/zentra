from calendar import monthrange
from datetime import date
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.db.models import Sum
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
from cuentas.models import NaturalezaCuentaChoices, PlanCuenta

Usuario = get_user_model()
ROLES_LECTURA = (Usuario.Rol.ADMIN, Usuario.Rol.CONTADOR, Usuario.Rol.CONSULTA)


class LibroDiarioView(RolRequeridoMixin, TemplateView):
    template_name = "libros/diario.html"
    roles_permitidos = ROLES_LECTURA

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        contexto["urls_libros"] = {"diario": reverse("libros:diario_json")}
        contexto["tipos_comprobante"] = TipoComprobanteChoices.choices
        return contexto


class LibroMayorView(RolRequeridoMixin, TemplateView):
    template_name = "libros/mayor.html"
    roles_permitidos = ROLES_LECTURA

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        contexto["urls_libros"] = {"mayor": reverse("libros:mayor_json")}
        return contexto


def _fecha_periodo(valor, campo):
    try:
        fecha = date.fromisoformat(valor)
    except (TypeError, ValueError):
        return None, f"El campo {campo} debe tener el formato YYYY-MM-DD."

    if fecha.isoformat() != valor:
        return None, f"El campo {campo} debe tener el formato YYYY-MM-DD."
    return fecha, None


def _serializar_linea(linea):
    return {
        "id": linea.id,
        "orden": linea.orden,
        "cuenta_id": linea.cuenta_id,
        "cuenta_codigo": linea.cuenta.codigo,
        "cuenta_nombre": linea.cuenta.nombre,
        "descripcion": linea.descripcion,
        "debe": f"{linea.debe:.2f}",
        "haber": f"{linea.haber:.2f}",
    }


@require_GET
@rol_requerido(*ROLES_LECTURA)
def diario_json(request):
    hoy = timezone.localdate()
    inicio_mes = hoy.replace(day=1)
    fin_mes = hoy.replace(day=monthrange(hoy.year, hoy.month)[1])

    valor_desde = request.GET.get("fecha_desde", inicio_mes.isoformat())
    valor_hasta = request.GET.get("fecha_hasta", fin_mes.isoformat())
    tipo = request.GET.get("tipo", "").strip()
    fecha_desde, error_desde = _fecha_periodo(valor_desde, "fecha_desde")
    fecha_hasta, error_hasta = _fecha_periodo(valor_hasta, "fecha_hasta")
    errores = {}
    if error_desde:
        errores["fecha_desde"] = [error_desde]
    if error_hasta:
        errores["fecha_hasta"] = [error_hasta]
    if tipo and tipo not in TipoComprobanteChoices.values:
        errores["tipo"] = ["Selecciona un tipo de comprobante válido."]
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

    comprobantes = (
        Comprobante.objects.filter(
            estado=EstadoComprobanteChoices.CONFIRMADO,
            fecha__gte=fecha_desde,
            fecha__lte=fecha_hasta,
        )
        .prefetch_related("lineas__cuenta")
        .order_by("fecha", "id")
    )
    if tipo:
        comprobantes = comprobantes.filter(tipo=tipo)
    resumen = comprobantes.aggregate(
        total_debe=Sum("total_debe"),
        total_haber=Sum("total_haber"),
    )
    data = [
        {
            "id": comprobante.id,
            "numero": comprobante.numero,
            "fecha": comprobante.fecha.isoformat(),
            "tipo": comprobante.tipo,
            "concepto": comprobante.concepto,
            "referencia": comprobante.referencia,
            "total_debe": f"{comprobante.total_debe:.2f}",
            "total_haber": f"{comprobante.total_haber:.2f}",
            "lineas": [
                _serializar_linea(linea)
                for linea in sorted(
                    comprobante.lineas.all(),
                    key=lambda linea: (0 if linea.debe > 0 else 1, linea.orden, linea.id),
                )
            ],
        }
        for comprobante in comprobantes
    ]

    return JsonResponse(
        {
            "ok": True,
            "periodo": {
                "fecha_desde": fecha_desde.isoformat(),
                "fecha_hasta": fecha_hasta.isoformat(),
            },
            "data": data,
            "totales": {
                "comprobantes": len(data),
                "total_debe": f"{resumen['total_debe'] or Decimal('0.00'):.2f}",
                "total_haber": f"{resumen['total_haber'] or Decimal('0.00'):.2f}",
            },
            "mensaje": "",
        }
    )


@require_GET
@rol_requerido(*ROLES_LECTURA)
def mayor_json(request):
    valor_cuenta = request.GET.get("cuenta_id", "")
    try:
        cuenta_id = int(valor_cuenta)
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
                "errores": {
                    "cuenta_id": ["Selecciona una cuenta de detalle válida."]
                },
                "mensaje": "La cuenta solicitada no es válida.",
            },
            status=400,
        )

    hoy = timezone.localdate()
    inicio_mes = hoy.replace(day=1)
    fin_mes = hoy.replace(day=monthrange(hoy.year, hoy.month)[1])
    valor_desde = request.GET.get("fecha_desde", inicio_mes.isoformat())
    valor_hasta = request.GET.get("fecha_hasta", fin_mes.isoformat())
    fecha_desde, error_desde = _fecha_periodo(valor_desde, "fecha_desde")
    fecha_hasta, error_hasta = _fecha_periodo(valor_hasta, "fecha_hasta")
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

    lineas_confirmadas = ComprobanteLinea.objects.filter(
        cuenta=cuenta,
        comprobante__estado=EstadoComprobanteChoices.CONFIRMADO,
    )
    saldo_previo = lineas_confirmadas.filter(
        comprobante__fecha__lt=fecha_desde
    ).aggregate(total_debe=Sum("debe"), total_haber=Sum("haber"))
    saldo = (saldo_previo["total_debe"] or Decimal("0.00")) - (
        saldo_previo["total_haber"] or Decimal("0.00")
    )
    if cuenta.naturaleza == NaturalezaCuentaChoices.ACREEDORA:
        saldo = -saldo
    saldo_anterior = saldo

    lineas = (
        lineas_confirmadas.filter(
            comprobante__fecha__gte=fecha_desde,
            comprobante__fecha__lte=fecha_hasta,
        )
        .select_related("comprobante")
        .order_by(
            "comprobante__fecha",
            "comprobante__correlativo",
            "comprobante_id",
            "orden",
            "id",
        )
    )
    data = []
    total_debe = Decimal("0.00")
    total_haber = Decimal("0.00")
    for linea in lineas:
        total_debe += linea.debe
        total_haber += linea.haber
        movimiento = linea.debe - linea.haber
        if cuenta.naturaleza == NaturalezaCuentaChoices.ACREEDORA:
            movimiento = -movimiento
        saldo += movimiento
        data.append(
            {
                "id": linea.id,
                "fecha": linea.comprobante.fecha.isoformat(),
                "comprobante_id": linea.comprobante_id,
                "comprobante_numero": linea.comprobante.numero,
                "concepto": linea.comprobante.concepto,
                "referencia": linea.comprobante.referencia,
                "descripcion": linea.descripcion,
                "debe": f"{linea.debe:.2f}",
                "haber": f"{linea.haber:.2f}",
                "saldo_acumulado": f"{saldo:.2f}",
            }
        )

    return JsonResponse(
        {
            "ok": True,
            "cuenta": {
                "id": cuenta.id,
                "codigo": cuenta.codigo,
                "nombre": cuenta.nombre,
                "naturaleza": cuenta.naturaleza,
            },
            "periodo": {
                "fecha_desde": fecha_desde.isoformat(),
                "fecha_hasta": fecha_hasta.isoformat(),
            },
            "saldo_anterior": f"{saldo_anterior:.2f}",
            "data": data,
            "totales": {
                "movimientos": len(data),
                "total_debe": f"{total_debe:.2f}",
                "total_haber": f"{total_haber:.2f}",
                "saldo_final": f"{saldo:.2f}",
            },
            "mensaje": "",
        }
    )
