import json

from django.contrib.auth import get_user_model
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import transaction
from django.db.models import Count, Q
from django.http import HttpResponseServerError, JsonResponse
from django.shortcuts import get_object_or_404
from django.template.loader import render_to_string
from django.utils import timezone
from django.views.decorators.http import require_GET, require_POST
from django.views.generic import TemplateView

from cuentas.models import PlanCuenta, TipoCuentaChoices

from .datatables import respuesta_datatable
from .forms import InformacionEmpresaForm, UsuarioCrearForm, UsuarioEditarForm
from .mixins import RolRequeridoMixin, rol_requerido
from .models import InformacionEmpresa

Usuario = get_user_model()
EMPRESA_CAMPOS = (
    "razon_social",
    "nombre_comercial",
    "tipo_sociedad",
    "nit",
    "actividad_economica",
    "direccion",
    "telefono",
    "correo",
    "representante_legal",
)


def _parsear_json(request):
    try:
        datos = json.loads(request.body.decode("utf-8") or "{}")
    except (UnicodeDecodeError, json.JSONDecodeError):
        return None
    return datos if isinstance(datos, dict) else None


def _serializar_usuario(usuario, actual_id=None):
    nombre = f"{usuario.first_name} {usuario.last_name}".strip() or usuario.username
    return {
        "id": usuario.id,
        "username": usuario.username,
        "first_name": usuario.first_name,
        "last_name": usuario.last_name,
        "nombre_completo": nombre,
        "email": usuario.email,
        "rol": usuario.rol,
        "rol_display": usuario.get_rol_display(),
        "is_active": usuario.is_active,
        "es_usuario_actual": usuario.id == actual_id,
    }


def _errores_formulario(form):
    return {campo: [str(msg) for msg in msgs] for campo, msgs in form.errors.items()}


def _serializar_empresa(empresa):
    return {campo: getattr(empresa, campo) for campo in EMPRESA_CAMPOS}


class DashboardView(LoginRequiredMixin, TemplateView):
    """Vista principal del panel inicial del sistema Contable."""

    template_name = "core/dashboard.html"

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        resumen_cuentas = PlanCuenta.objects.aggregate(
            activas=Count("id", filter=Q(activa=True)),
            activas_con_movimientos=Count(
                "id",
                filter=Q(activa=True, acepta_movimientos=True),
            ),
            inactivas=Count("id", filter=Q(activa=False)),
        )
        cuentas_por_tipo = dict(
            PlanCuenta.objects.filter(activa=True)
            .values("tipo_cuenta")
            .annotate(total=Count("id"))
            .values_list("tipo_cuenta", "total")
        )

        contexto["kpis"] = {
            "cuentas_activas": resumen_cuentas["activas"],
            "cuentas_activas_con_movimientos": resumen_cuentas["activas_con_movimientos"],
            "cuentas_inactivas": resumen_cuentas["inactivas"],
            "usuarios_activos": Usuario.objects.filter(is_active=True).count(),
        }
        contexto["grafico_cuentas"] = {
            "labels": [etiqueta for _, etiqueta in TipoCuentaChoices.choices],
            "data": [
                cuentas_por_tipo.get(tipo, 0)
                for tipo, _ in TipoCuentaChoices.choices
            ],
        }
        return contexto


class InformacionEmpresaView(RolRequeridoMixin, TemplateView):
    """Pantalla de datos institucionales para administración y contabilidad."""

    roles_permitidos = (Usuario.Rol.ADMIN, Usuario.Rol.CONTADOR)
    template_name = "core/empresa.html"


@require_GET
@rol_requerido(Usuario.Rol.ADMIN, Usuario.Rol.CONTADOR)
def empresa_datos_json(request):
    empresa = InformacionEmpresa.objects.filter(pk=1).first()
    datos = _serializar_empresa(empresa) if empresa else {}
    return JsonResponse({"ok": True, "data": datos})


@require_POST
@rol_requerido(Usuario.Rol.ADMIN, Usuario.Rol.CONTADOR)
def empresa_guardar_json(request):
    datos = _parsear_json(request)
    if datos is None:
        return JsonResponse(
            {"ok": False, "errores": {}, "mensaje": "Cuerpo JSON inválido."},
            status=400,
        )

    empresa_existente = InformacionEmpresa.objects.filter(pk=1).first()
    form = InformacionEmpresaForm(datos, instance=empresa_existente)
    if not form.is_valid():
        return JsonResponse(
            {
                "ok": False,
                "errores": _errores_formulario(form),
                "mensaje": "Revisa los datos ingresados.",
            },
            status=400,
        )

    with transaction.atomic():
        empresa = form.save(commit=False)
        if empresa_existente is None:
            empresa.pk = 1
        empresa.save()

    return JsonResponse(
        {
            "ok": True,
            "data": _serializar_empresa(empresa),
            "mensaje": "Información de la empresa guardada correctamente.",
        },
        status=201 if empresa_existente is None else 200,
    )


class UsuariosListaView(RolRequeridoMixin, TemplateView):
    """Administración básica de usuarios y roles del sistema."""

    roles_permitidos = (Usuario.Rol.ADMIN,)
    template_name = "core/usuarios.html"

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        contexto["roles"] = Usuario.Rol.choices
        return contexto


@require_GET
@rol_requerido(Usuario.Rol.ADMIN)
def usuarios_datatable_json(request):
    queryset = Usuario.objects.all().order_by("username")
    actual_id = request.user.id
    return respuesta_datatable(
        request,
        queryset,
        columnas=("username", "first_name", "email", "rol", "is_active"),
        campos_busqueda=("username", "first_name", "last_name", "email"),
        transformar=lambda u: _serializar_usuario(u, actual_id=actual_id),
    )


@require_POST
@rol_requerido(Usuario.Rol.ADMIN)
def usuario_crear_json(request):
    datos = _parsear_json(request)
    if datos is None:
        return JsonResponse(
            {"ok": False, "errores": {}, "mensaje": "Cuerpo JSON inválido."},
            status=400,
        )

    form = UsuarioCrearForm(datos)
    if not form.is_valid():
        return JsonResponse(
            {
                "ok": False,
                "errores": _errores_formulario(form),
                "mensaje": "Revisa los datos ingresados.",
            },
            status=400,
        )

    with transaction.atomic():
        usuario = form.save()

    return JsonResponse(
        {
            "ok": True,
            "data": _serializar_usuario(usuario, actual_id=request.user.id),
            "mensaje": "Usuario creado correctamente.",
        },
        status=201,
    )


@require_POST
@rol_requerido(Usuario.Rol.ADMIN)
def usuario_editar_json(request, pk):
    usuario = get_object_or_404(Usuario, pk=pk)
    datos = _parsear_json(request)
    if datos is None:
        return JsonResponse(
            {"ok": False, "errores": {}, "mensaje": "Cuerpo JSON inválido."},
            status=400,
        )

    form = UsuarioEditarForm(datos, instance=usuario)
    if not form.is_valid():
        return JsonResponse(
            {
                "ok": False,
                "errores": _errores_formulario(form),
                "mensaje": "Revisa los datos ingresados.",
            },
            status=400,
        )

    if usuario.id == request.user.id and form.cleaned_data["rol"] != Usuario.Rol.ADMIN:
        return JsonResponse(
            {
                "ok": False,
                "errores": {"rol": ["No puedes quitarte el rol de administrador."]},
                "mensaje": "No puedes cambiar tu propio rol de administrador.",
            },
            status=400,
        )

    with transaction.atomic():
        usuario_actualizado = form.save()

    return JsonResponse(
        {
            "ok": True,
            "data": _serializar_usuario(usuario_actualizado, actual_id=request.user.id),
            "mensaje": "Usuario actualizado correctamente.",
        }
    )


@require_POST
@rol_requerido(Usuario.Rol.ADMIN)
def usuario_estado_json(request, pk):
    usuario = get_object_or_404(Usuario, pk=pk)
    if usuario.id == request.user.id:
        return JsonResponse(
            {
                "ok": False,
                "errores": {},
                "mensaje": "No puedes desactivar tu propio usuario.",
            },
            status=400,
        )

    with transaction.atomic():
        usuario.is_active = not usuario.is_active
        usuario.save(update_fields=["is_active"])

    estado_texto = "activado" if usuario.is_active else "desactivado"
    return JsonResponse(
        {
            "ok": True,
            "data": _serializar_usuario(usuario, actual_id=request.user.id),
            "mensaje": f"Usuario {estado_texto} correctamente.",
        }
    )


def server_error(request):
    """Handler 500 robusto: no usa context processors ni la base de datos."""
    try:
        html = render_to_string(
            "500.html",
            {"request_path": request.path, "ahora": timezone.now()},
        )
    except Exception:
        html = (
            "<!doctype html><html lang='es'><meta charset='utf-8'>"
            "<title>Error del servidor</title>"
            "<h1>Error del servidor</h1>"
            "<p>Algo salió mal. Intenta de nuevo en unos minutos.</p></html>"
        )
    return HttpResponseServerError(html)
