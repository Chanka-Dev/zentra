import json

from django.contrib.auth import get_user_model
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.urls import reverse
from django.views.decorators.http import require_GET, require_POST
from django.views.generic import TemplateView

from core.datatables import respuesta_datatable
from core.mixins import RolRequeridoMixin, rol_requerido
from cuentas.models import PlanCuenta

from .models import Comprobante, EstadoComprobanteChoices, TipoComprobanteChoices
from .services import (
    ErrorValidacionComprobante,
    actualizar_comprobante,
    anular_comprobante,
    confirmar_comprobante,
    crear_comprobante,
)

Usuario = get_user_model()
ROLES_LECTURA = (Usuario.Rol.ADMIN, Usuario.Rol.CONTADOR, Usuario.Rol.CONSULTA)
ROLES_ESCRITURA = (Usuario.Rol.ADMIN, Usuario.Rol.CONTADOR)


class ComprobantesView(RolRequeridoMixin, TemplateView):
    template_name = "comprobantes/lista.html"
    roles_permitidos = ROLES_LECTURA

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        contexto["urls_comprobantes"] = {
            "datos": reverse("comprobantes:datatable_json"),
            "cuentas": reverse("comprobantes:cuentas_json"),
            "crear": reverse("comprobantes:crear_json"),
            "detalle": reverse("comprobantes:detalle_json", args=(0,)).replace(
                "/0/", "/{id}/", 1
            ),
            "editar": reverse("comprobantes:editar_json", args=(0,)).replace(
                "/0/editar/", "/{id}/editar/", 1
            ),
            "confirmar": reverse("comprobantes:confirmar_json", args=(0,)).replace(
                "/0/confirmar/", "/{id}/confirmar/", 1
            ),
            "anular": reverse("comprobantes:anular_json", args=(0,)).replace(
                "/0/anular/", "/{id}/anular/", 1
            ),
        }
        contexto["tipos_comprobante"] = TipoComprobanteChoices.choices
        contexto["estados_comprobante"] = EstadoComprobanteChoices.choices
        contexto["puede_editar"] = (
            self.request.user.is_superuser or self.request.user.rol in ROLES_ESCRITURA
        )
        contexto["encabezados_tabla"] = (
            "Número",
            "Fecha",
            "Tipo",
            "Concepto",
            "Debe",
            "Haber",
            "Estado",
            "Acciones",
        )
        return contexto


def _parsear_json(request):
    try:
        datos = json.loads(request.body.decode("utf-8") or "{}")
    except (UnicodeDecodeError, json.JSONDecodeError):
        return None
    return datos if isinstance(datos, dict) else None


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


def _serializar_comprobante(comprobante, incluir_lineas=False):
    datos = {
        "id": comprobante.id,
        "numero": comprobante.numero,
        "correlativo": comprobante.correlativo,
        "gestion": comprobante.gestion,
        "tipo": comprobante.tipo,
        "tipo_display": comprobante.get_tipo_display(),
        "fecha": comprobante.fecha.isoformat(),
        "concepto": comprobante.concepto,
        "referencia": comprobante.referencia,
        "estado": comprobante.estado,
        "estado_display": comprobante.get_estado_display(),
        "total_debe": f"{comprobante.total_debe:.2f}",
        "total_haber": f"{comprobante.total_haber:.2f}",
        "creado_por": comprobante.creado_por.username if comprobante.creado_por_id else None,
        "confirmado_por": (
            comprobante.confirmado_por.username if comprobante.confirmado_por_id else None
        ),
        "fecha_confirmacion": (
            comprobante.fecha_confirmacion.isoformat() if comprobante.fecha_confirmacion else None
        ),
        "anulado_por": comprobante.anulado_por.username if comprobante.anulado_por_id else None,
        "fecha_anulacion": (
            comprobante.fecha_anulacion.isoformat() if comprobante.fecha_anulacion else None
        ),
        "motivo_anulacion": comprobante.motivo_anulacion,
    }
    if incluir_lineas:
        lineas_ordenadas = sorted(
            comprobante.lineas.all(),
            key=lambda linea: (0 if linea.debe > 0 else 1, linea.orden, linea.id),
        )
        datos["lineas"] = [_serializar_linea(linea) for linea in lineas_ordenadas]
    return datos


@require_GET
@rol_requerido(*ROLES_LECTURA)
def datatable_json(request):
    queryset = Comprobante.objects.select_related("creado_por", "confirmado_por", "anulado_por")
    return respuesta_datatable(
        request,
        queryset,
        columnas=(
            "numero",
            "fecha",
            "tipo",
            "concepto",
            "total_debe",
            "total_haber",
            "estado",
        ),
        campos_busqueda=("numero", "concepto", "referencia"),
        transformar=lambda comp: _serializar_comprobante(comp, incluir_lineas=False),
        filtros={
            "tipo": "tipo",
            "estado": "estado",
            "fecha_desde": "fecha__gte",
            "fecha_hasta": "fecha__lte",
        },
        totales={"total_debe": "total_debe", "total_haber": "total_haber"},
    )


@require_GET
@rol_requerido(*ROLES_LECTURA)
def cuentas_json(request):
    queryset = PlanCuenta.objects.filter(activa=True, acepta_movimientos=True).order_by("codigo")
    busqueda = request.GET.get("q", "").strip()
    if busqueda:
        queryset = queryset.filter(Q(codigo__icontains=busqueda) | Q(nombre__icontains=busqueda))

    datos = [
        {
            "id": c.id,
            "codigo": c.codigo,
            "nombre": c.nombre,
            "tipo_cuenta": c.tipo_cuenta,
            "naturaleza": c.naturaleza,
        }
        for c in queryset
    ]
    return JsonResponse({"ok": True, "data": datos, "mensaje": ""})


@require_GET
@rol_requerido(*ROLES_LECTURA)
def detalle_json(request, pk):
    comprobante = get_object_or_404(
        Comprobante.objects.select_related(
            "creado_por", "confirmado_por", "anulado_por"
        ).prefetch_related("lineas__cuenta"),
        pk=pk,
    )
    return JsonResponse(
        {
            "ok": True,
            "data": _serializar_comprobante(comprobante, incluir_lineas=True),
            "mensaje": "",
        }
    )


@require_POST
@rol_requerido(*ROLES_ESCRITURA)
def crear_json(request):
    datos = _parsear_json(request)
    if datos is None:
        return JsonResponse(
            {"ok": False, "errores": {}, "mensaje": "Cuerpo JSON inválido."},
            status=400,
        )

    try:
        comprobante = crear_comprobante(datos, request.user)
    except ErrorValidacionComprobante as exc:
        return JsonResponse(
            {"ok": False, "errores": exc.errores, "mensaje": exc.mensaje},
            status=exc.status,
        )

    mensaje = (
        f"Comprobante {comprobante.numero} registrado y confirmado correctamente."
        if comprobante.estado == "confirmado"
        else f"Comprobante {comprobante.numero} guardado en borrador."
    )
    return JsonResponse(
        {
            "ok": True,
            "data": _serializar_comprobante(comprobante, incluir_lineas=True),
            "mensaje": mensaje,
        },
        status=201,
    )


@require_POST
@rol_requerido(*ROLES_ESCRITURA)
def editar_json(request, pk):
    datos = _parsear_json(request)
    if datos is None:
        return JsonResponse(
            {"ok": False, "errores": {}, "mensaje": "Cuerpo JSON inválido."},
            status=400,
        )

    try:
        comprobante = actualizar_comprobante(pk, datos, request.user)
    except ErrorValidacionComprobante as exc:
        return JsonResponse(
            {"ok": False, "errores": exc.errores, "mensaje": exc.mensaje},
            status=exc.status,
        )

    return JsonResponse(
        {
            "ok": True,
            "data": _serializar_comprobante(comprobante, incluir_lineas=True),
            "mensaje": f"Comprobante {comprobante.numero} actualizado correctamente.",
        }
    )


@require_POST
@rol_requerido(*ROLES_ESCRITURA)
def confirmar_json(request, pk):
    try:
        comprobante = confirmar_comprobante(pk, request.user)
    except ErrorValidacionComprobante as exc:
        return JsonResponse(
            {"ok": False, "errores": exc.errores, "mensaje": exc.mensaje},
            status=exc.status,
        )

    return JsonResponse(
        {
            "ok": True,
            "data": _serializar_comprobante(comprobante, incluir_lineas=True),
            "mensaje": f"Comprobante {comprobante.numero} confirmado correctamente.",
        }
    )


@require_POST
@rol_requerido(*ROLES_ESCRITURA)
def anular_json(request, pk):
    datos = _parsear_json(request)
    if datos is None:
        return JsonResponse(
            {"ok": False, "errores": {}, "mensaje": "Cuerpo JSON inválido."},
            status=400,
        )

    try:
        comprobante = anular_comprobante(pk, datos.get("motivo", ""), request.user)
    except ErrorValidacionComprobante as exc:
        return JsonResponse(
            {"ok": False, "errores": exc.errores, "mensaje": exc.mensaje},
            status=exc.status,
        )

    return JsonResponse(
        {
            "ok": True,
            "data": _serializar_comprobante(comprobante, incluir_lineas=True),
            "mensaje": f"Comprobante {comprobante.numero} anulado correctamente.",
        }
    )
