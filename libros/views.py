from calendar import monthrange
from datetime import date
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.db.models import Sum
from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.http import require_GET

from comprobantes.models import Comprobante, EstadoComprobanteChoices
from core.mixins import rol_requerido

Usuario = get_user_model()
ROLES_LECTURA = (Usuario.Rol.ADMIN, Usuario.Rol.CONTADOR, Usuario.Rol.CONSULTA)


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

    comprobantes = (
        Comprobante.objects.filter(
            estado=EstadoComprobanteChoices.CONFIRMADO,
            fecha__gte=fecha_desde,
            fecha__lte=fecha_hasta,
        )
        .prefetch_related("lineas__cuenta")
        .order_by("fecha", "correlativo", "id")
    )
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
            "lineas": [_serializar_linea(linea) for linea in comprobante.lineas.all()],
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
