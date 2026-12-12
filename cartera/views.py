from django.contrib.auth import get_user_model
from django.db import transaction
from django.http import JsonResponse
from django.views.decorators.http import require_GET, require_POST

from core.api import errores_formulario, parsear_json
from core.datatables import respuesta_datatable
from core.mixins import rol_requerido

from .forms import ClienteForm, ProveedorForm
from .models import Cliente, Proveedor

Usuario = get_user_model()
ROLES_LECTURA = (Usuario.Rol.ADMIN, Usuario.Rol.CONTADOR, Usuario.Rol.CONSULTA)
ROLES_ESCRITURA = (Usuario.Rol.ADMIN, Usuario.Rol.CONTADOR)


def _error(mensaje, status, errores=None):
    return JsonResponse(
        {"ok": False, "errores": errores or {}, "mensaje": mensaje},
        status=status,
    )


def _serializar_persona(persona, *, incluir_tipo=False):
    data = {
        "id": persona.pk,
        "nombre": persona.nombre,
        "nit": persona.nit,
        "ci": persona.ci,
        "telefono": persona.telefono,
        "email": persona.email,
        "direccion": persona.direccion,
        "ciudad": persona.ciudad,
        "pais": persona.pais,
        "activo": persona.activo,
    }
    if incluir_tipo:
        data["tipo"] = persona.tipo
        data["tipo_display"] = persona.get_tipo_display()
    return data


def _lista_personas_json(request, modelo, *, incluir_tipo=False):
    return respuesta_datatable(
        request,
        modelo.objects.all(),
        columnas=("nombre", "nit", "ci", "telefono", "email", "activo"),
        campos_busqueda=("nombre", "nit", "ci", "telefono", "email", "ciudad"),
        transformar=lambda persona: _serializar_persona(
            persona,
            incluir_tipo=incluir_tipo,
        ),
        filtros={"activo": "activo"},
    )


def _detalle_persona_json(pk, modelo, *, incluir_tipo=False):
    persona = modelo.objects.filter(pk=pk).first()
    if persona is None:
        return _error("El registro indicado no existe.", 404)
    return JsonResponse(
        {"ok": True, "data": _serializar_persona(persona, incluir_tipo=incluir_tipo), "mensaje": ""}
    )


def _crear_persona_json(request, formulario, *, incluir_tipo=False):
    datos = parsear_json(request)
    if datos is None:
        return _error("Cuerpo JSON inválido.", 400)
    form = formulario(datos)
    if not form.is_valid():
        return _error("Revisa los datos ingresados.", 400, errores_formulario(form))
    with transaction.atomic():
        persona = form.save()
    return JsonResponse(
        {
            "ok": True,
            "data": _serializar_persona(persona, incluir_tipo=incluir_tipo),
            "mensaje": "Registro creado correctamente.",
        },
        status=201,
    )


def _editar_persona_json(request, pk, modelo, formulario, *, incluir_tipo=False):
    persona = modelo.objects.filter(pk=pk).first()
    if persona is None:
        return _error("El registro indicado no existe.", 404)
    datos = parsear_json(request)
    if datos is None:
        return _error("Cuerpo JSON inválido.", 400)
    form = formulario(datos, instance=persona)
    if not form.is_valid():
        return _error("Revisa los datos ingresados.", 400, errores_formulario(form))
    with transaction.atomic():
        persona = form.save()
    return JsonResponse(
        {
            "ok": True,
            "data": _serializar_persona(persona, incluir_tipo=incluir_tipo),
            "mensaje": "Registro actualizado correctamente.",
        }
    )


def _cambiar_estado_persona_json(pk, modelo):
    with transaction.atomic():
        persona = modelo.objects.select_for_update().filter(pk=pk).first()
        if persona is None:
            return _error("El registro indicado no existe.", 404)
        persona.activo = not persona.activo
        persona.save(update_fields=("activo", "modificado"))
    return JsonResponse(
        {
            "ok": True,
            "data": _serializar_persona(persona, incluir_tipo=isinstance(persona, Cliente)),
            "mensaje": "Registro activado correctamente."
            if persona.activo
            else "Registro desactivado correctamente.",
        }
    )


@require_GET
@rol_requerido(*ROLES_LECTURA)
def clientes_datos_json(request):
    return _lista_personas_json(request, Cliente, incluir_tipo=True)


@require_GET
@rol_requerido(*ROLES_LECTURA)
def cliente_detalle_json(request, pk):
    return _detalle_persona_json(pk, Cliente, incluir_tipo=True)


@require_POST
@rol_requerido(*ROLES_ESCRITURA)
def cliente_crear_json(request):
    return _crear_persona_json(request, ClienteForm, incluir_tipo=True)


@require_POST
@rol_requerido(*ROLES_ESCRITURA)
def cliente_editar_json(request, pk):
    return _editar_persona_json(request, pk, Cliente, ClienteForm, incluir_tipo=True)


@require_POST
@rol_requerido(*ROLES_ESCRITURA)
def cliente_estado_json(request, pk):
    return _cambiar_estado_persona_json(pk, Cliente)


@require_GET
@rol_requerido(*ROLES_LECTURA)
def proveedores_datos_json(request):
    return _lista_personas_json(request, Proveedor)


@require_GET
@rol_requerido(*ROLES_LECTURA)
def proveedor_detalle_json(request, pk):
    return _detalle_persona_json(pk, Proveedor)


@require_POST
@rol_requerido(*ROLES_ESCRITURA)
def proveedor_crear_json(request):
    return _crear_persona_json(request, ProveedorForm)


@require_POST
@rol_requerido(*ROLES_ESCRITURA)
def proveedor_editar_json(request, pk):
    return _editar_persona_json(request, pk, Proveedor, ProveedorForm)


@require_POST
@rol_requerido(*ROLES_ESCRITURA)
def proveedor_estado_json(request, pk):
    return _cambiar_estado_persona_json(pk, Proveedor)
