from django.contrib.auth import get_user_model
from django.db import transaction
from django.http import JsonResponse
from django.urls import reverse
from django.views.decorators.http import require_GET, require_POST
from django.views.generic import TemplateView

from core.api import errores_formulario, parsear_json
from core.datatables import respuesta_datatable
from core.mixins import RolRequeridoMixin, rol_requerido

from .forms import PlanCuentaForm
from .models import (
    NaturalezaCuentaChoices,
    PlanCuenta,
    TipoCuentaChoices,
)

Usuario = get_user_model()
ROLES_LECTURA = (Usuario.Rol.ADMIN, Usuario.Rol.CONTADOR, Usuario.Rol.CONSULTA)
ROLES_ESCRITURA = (Usuario.Rol.ADMIN, Usuario.Rol.CONTADOR)


class PlanCuentasView(RolRequeridoMixin, TemplateView):
    template_name = "cuentas/plan_cuentas.html"
    roles_permitidos = ROLES_LECTURA

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        contexto["urls_plan_cuentas"] = {
            "datos": reverse("cuentas:plan_cuentas_datos"),
            "crear": reverse("cuentas:plan_cuenta_crear"),
            "detalle": reverse("cuentas:plan_cuenta_detalle", args=(0,)).replace(
                "/0/", "/{id}/", 1
            ),
            "editar": reverse("cuentas:plan_cuenta_editar", args=(0,)).replace(
                "/0/", "/{id}/", 1
            ),
            "estado": reverse("cuentas:plan_cuenta_estado", args=(0,)).replace(
                "/0/", "/{id}/", 1
            ),
        }
        contexto["tipos_cuenta"] = TipoCuentaChoices.choices
        contexto["subtipos"] = PlanCuentaForm.base_fields["subtipo"].choices
        contexto["naturalezas"] = NaturalezaCuentaChoices.choices
        contexto["puede_editar"] = bool(
            self.request.user.is_superuser or self.request.user.rol in ROLES_ESCRITURA
        )
        contexto["encabezados_tabla"] = (
            "Código",
            "Nombre",
            "Tipo",
            "Subtipo",
            "Nivel",
            "Movimientos",
            "Estado",
        )
        if contexto["puede_editar"]:
            contexto["encabezados_tabla"] += ("Acciones",)
        return contexto


def _serializar_cuenta(cuenta):
    return {
        "id": cuenta.pk,
        "codigo": cuenta.codigo,
        "nombre": cuenta.nombre,
        "tipo_cuenta": cuenta.tipo_cuenta,
        "tipo_cuenta_display": cuenta.get_tipo_cuenta_display(),
        "subtipo": cuenta.subtipo,
        "nivel": cuenta.nivel,
        "acepta_movimientos": cuenta.acepta_movimientos,
        "activa": cuenta.activa,
        "naturaleza": cuenta.naturaleza,
        "naturaleza_display": cuenta.get_naturaleza_display(),
        "cuenta_padre_id": cuenta.cuenta_padre_id,
        "cuenta_padre_codigo": cuenta.cuenta_padre.codigo if cuenta.cuenta_padre_id else None,
        "cuenta_padre_nombre": cuenta.cuenta_padre.nombre if cuenta.cuenta_padre_id else None,
    }


def _error(mensaje, status, errores=None):
    return JsonResponse(
        {"ok": False, "errores": errores or {}, "mensaje": mensaje},
        status=status,
    )


def _buscar_cuenta(pk, *, bloquear=False):
    queryset = PlanCuenta.objects.select_related("cuenta_padre")
    if bloquear:
        queryset = queryset.select_for_update(of=("self",))
    return queryset.filter(pk=pk).first()


@require_GET
@rol_requerido(*ROLES_LECTURA)
def plan_cuentas_datos_json(request):
    queryset = PlanCuenta.objects.select_related("cuenta_padre").all()
    return respuesta_datatable(
        request,
        queryset,
        columnas=(
            "codigo",
            "nombre",
            "tipo_cuenta",
            "subtipo",
            "nivel",
            "acepta_movimientos",
            "activa",
        ),
        campos_busqueda=("codigo", "nombre", "subtipo", "cuenta_padre__nombre"),
        transformar=_serializar_cuenta,
        filtros={"tipo_cuenta": "tipo_cuenta", "activa": "activa"},
    )


@require_GET
@rol_requerido(*ROLES_LECTURA)
def plan_cuenta_detalle_json(request, pk):
    cuenta = _buscar_cuenta(pk)
    if cuenta is None:
        return _error("La cuenta indicada no existe.", 404)
    return JsonResponse(
        {
            "ok": True,
            "data": _serializar_cuenta(cuenta),
            "mensaje": "",
        }
    )


@require_POST
@rol_requerido(*ROLES_ESCRITURA)
def plan_cuenta_crear_json(request):
    datos = parsear_json(request)
    if datos is None:
        return _error("Cuerpo JSON inválido.", 400)

    form = PlanCuentaForm(datos)
    if not form.is_valid():
        return _error("Revisa los datos ingresados.", 400, errores_formulario(form))

    with transaction.atomic():
        cuenta = form.save()

    return JsonResponse(
        {
            "ok": True,
            "data": _serializar_cuenta(
                PlanCuenta.objects.select_related("cuenta_padre").get(pk=cuenta.pk)
            ),
            "mensaje": "Cuenta creada correctamente.",
        },
        status=201,
    )


@require_POST
@rol_requerido(*ROLES_ESCRITURA)
def plan_cuenta_editar_json(request, pk):
    cuenta = _buscar_cuenta(pk)
    if cuenta is None:
        return _error("La cuenta indicada no existe.", 404)
    datos = parsear_json(request)
    if datos is None:
        return _error("Cuerpo JSON inválido.", 400)

    form = PlanCuentaForm(datos, instance=cuenta)
    if not form.is_valid():
        return _error("Revisa los datos ingresados.", 400, errores_formulario(form))

    with transaction.atomic():
        cuenta = form.save()

    return JsonResponse(
        {
            "ok": True,
            "data": _serializar_cuenta(
                PlanCuenta.objects.select_related("cuenta_padre").get(pk=cuenta.pk)
            ),
            "mensaje": "Cuenta actualizada correctamente.",
        }
    )


@require_POST
@rol_requerido(*ROLES_ESCRITURA)
def plan_cuenta_estado_json(request, pk):
    with transaction.atomic():
        cuenta = _buscar_cuenta(pk, bloquear=True)
        if cuenta is None:
            return _error("La cuenta indicada no existe.", 404)
        if cuenta.activa and cuenta.subcuentas.filter(activa=True).exists():
            return _error(
                "No se puede desactivar una cuenta que tiene subcuentas activas.",
                409,
            )
        if not cuenta.activa and cuenta.cuenta_padre_id and not cuenta.cuenta_padre.activa:
            return _error(
                "No se puede activar la cuenta mientras su cuenta padre esté inactiva.",
                409,
            )
        cuenta.activa = not cuenta.activa
        cuenta.save(update_fields=("activa", "modificado"))

    estado = "activada" if cuenta.activa else "desactivada"
    return JsonResponse(
        {
            "ok": True,
            "data": _serializar_cuenta(cuenta),
            "mensaje": f"Cuenta {estado} correctamente.",
        }
    )
