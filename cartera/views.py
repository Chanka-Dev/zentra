import json
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db.models import Sum
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.views.decorators.http import require_GET, require_POST
from django.views.generic import TemplateView

from core.datatables import respuesta_datatable
from core.mixins import RolRequeridoMixin, rol_requerido

from .models import (
    Cliente,
    CuentaCartera,
    EstadoCarteraChoices,
    MetodoPagoChoices,
    Proveedor,
    TipoCarteraChoices,
    TipoClienteChoices,
)
from .services import (
    ErrorValidacionCartera,
    anular_cuenta_cartera,
    crear_cuenta_cartera,
    registrar_movimiento_cartera,
)

Usuario = get_user_model()
ROLES_LECTURA = (Usuario.Rol.ADMIN, Usuario.Rol.CONTADOR, Usuario.Rol.CONSULTA)
ROLES_ESCRITURA = (Usuario.Rol.ADMIN, Usuario.Rol.CONTADOR)
CERO = Decimal("0.00")


def _parsear_json(request):
    try:
        datos = json.loads(request.body.decode("utf-8") or "{}")
    except (UnicodeDecodeError, json.JSONDecodeError):
        return None
    return datos if isinstance(datos, dict) else None


def _validar_tercero(modelo, datos, instance=None, incluir_tipo=False):
    errores = {}
    codigo = str(datos.get("codigo") or "").strip()
    nombre = str(datos.get("nombre") or "").strip()
    nit = str(datos.get("nit") or "").strip() or None
    ci = str(datos.get("ci") or "").strip() or None
    telefono = str(datos.get("telefono") or "").strip() or None
    email = str(datos.get("email") or "").strip() or None
    direccion = str(datos.get("direccion") or "").strip()
    ciudad = str(datos.get("ciudad") or "").strip()
    pais = str(datos.get("pais") or "Bolivia").strip() or "Bolivia"

    if not codigo:
        errores["codigo"] = ["Ingresa el código."]
    elif len(codigo) > 30:
        errores["codigo"] = ["El código no debe exceder 30 caracteres."]
    else:
        qs = modelo.objects.filter(codigo=codigo)
        if instance is not None:
            qs = qs.exclude(pk=instance.pk)
        if qs.exists():
            errores["codigo"] = ["Ya existe un registro con ese código."]

    if not nombre:
        errores["nombre"] = ["Ingresa el nombre o razón social."]
    elif len(nombre) > 180:
        errores["nombre"] = ["El nombre no debe exceder 180 caracteres."]

    if ci:
        qs = modelo.objects.filter(ci=ci)
        if instance is not None:
            qs = qs.exclude(pk=instance.pk)
        if qs.exists():
            errores["ci"] = ["Ya existe un registro con ese CI."]

    if email:
        try:
            validate_email(email)
        except ValidationError:
            errores["email"] = ["Ingresa un correo electrónico válido."]
        else:
            qs = modelo.objects.filter(email=email)
            if instance is not None:
                qs = qs.exclude(pk=instance.pk)
            if qs.exists():
                errores["email"] = ["Ya existe un registro con ese correo."]

    if modelo is Cliente and telefono:
        qs = modelo.objects.filter(telefono=telefono)
        if instance is not None:
            qs = qs.exclude(pk=instance.pk)
        if qs.exists():
            errores["telefono"] = ["Ya existe un cliente con ese teléfono."]

    limpio = {
        "codigo": codigo,
        "nombre": nombre,
        "nit": nit,
        "ci": ci,
        "telefono": telefono,
        "email": email,
        "direccion": direccion,
        "ciudad": ciudad,
        "pais": pais,
    }
    if incluir_tipo:
        tipo = str(datos.get("tipo") or TipoClienteChoices.EMPRESA).strip()
        if tipo not in TipoClienteChoices.values:
            errores["tipo"] = ["Selecciona un tipo válido (persona o empresa)."]
        limpio["tipo"] = tipo

    return limpio, errores


def _serializar_cliente(cliente):
    return {
        "id": cliente.id,
        "codigo": cliente.codigo,
        "nombre": cliente.nombre,
        "tipo": cliente.tipo,
        "tipo_display": cliente.get_tipo_display(),
        "nit": cliente.nit or "",
        "ci": cliente.ci or "",
        "telefono": cliente.telefono or "",
        "email": cliente.email or "",
        "direccion": cliente.direccion,
        "ciudad": cliente.ciudad,
        "pais": cliente.pais,
        "activo": cliente.activo,
    }


def _serializar_proveedor(proveedor):
    return {
        "id": proveedor.id,
        "codigo": proveedor.codigo,
        "nombre": proveedor.nombre,
        "nit": proveedor.nit or "",
        "ci": proveedor.ci or "",
        "telefono": proveedor.telefono or "",
        "email": proveedor.email or "",
        "direccion": proveedor.direccion,
        "ciudad": proveedor.ciudad,
        "pais": proveedor.pais,
        "activo": proveedor.activo,
    }


def _serializar_cuenta(cuenta, hoy=None):
    hoy = hoy or timezone.localdate()
    es_vencida = (
        cuenta.estado in (EstadoCarteraChoices.PENDIENTE, EstadoCarteraChoices.PARCIAL)
        and cuenta.fecha_vencimiento < hoy
    )
    tercero = cuenta.cliente if cuenta.tipo == TipoCarteraChoices.POR_COBRAR else cuenta.proveedor
    return {
        "id": cuenta.id,
        "numero_documento": cuenta.numero_documento,
        "tipo": cuenta.tipo,
        "tipo_display": cuenta.get_tipo_display(),
        "tercero_id": tercero.id if tercero else None,
        "tercero_nombre": tercero.nombre if tercero else "",
        "tercero_codigo": tercero.codigo if tercero else "",
        "descripcion": cuenta.descripcion,
        "fecha_emision": cuenta.fecha_emision.isoformat(),
        "fecha_vencimiento": cuenta.fecha_vencimiento.isoformat(),
        "monto_total": f"{cuenta.monto_total:.2f}",
        "monto_pagado": f"{cuenta.monto_pagado:.2f}",
        "saldo_pendiente": f"{cuenta.saldo_pendiente:.2f}",
        "estado": cuenta.estado,
        "estado_display": cuenta.get_estado_display(),
        "es_vencida": es_vencida,
    }


def _puede_escribir(usuario):
    return bool(usuario.is_superuser or usuario.rol in ROLES_ESCRITURA)


class TercerosView(RolRequeridoMixin, TemplateView):
    template_name = "cartera/terceros.html"
    roles_permitidos = ROLES_LECTURA

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        contexto["tipos_cliente"] = TipoClienteChoices.choices
        contexto["puede_escribir"] = _puede_escribir(self.request.user)
        return contexto


class CuentasCarteraView(RolRequeridoMixin, TemplateView):
    template_name = "cartera/cuentas.html"
    roles_permitidos = ROLES_LECTURA

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        contexto["tipos_cartera"] = TipoCarteraChoices.choices
        contexto["estados_cartera"] = EstadoCarteraChoices.choices
        contexto["metodos_pago"] = MetodoPagoChoices.choices
        contexto["puede_escribir"] = _puede_escribir(self.request.user)
        contexto["hoy_iso"] = timezone.localdate().isoformat()
        return contexto


@require_GET
@rol_requerido(*ROLES_LECTURA)
def clientes_datatable_json(request):
    return respuesta_datatable(
        request,
        Cliente.objects.all(),
        columnas=("codigo", "nombre", "tipo", "nit", "telefono", "ciudad", "activo"),
        campos_busqueda=("codigo", "nombre", "nit", "ci", "email", "ciudad"),
        transformar=_serializar_cliente,
    )


@require_POST
@rol_requerido(*ROLES_ESCRITURA)
def cliente_crear_json(request):
    datos = _parsear_json(request)
    if datos is None:
        return JsonResponse(
            {"ok": False, "errores": {}, "mensaje": "El cuerpo JSON no es válido."},
            status=400,
        )
    limpio, errores = _validar_tercero(Cliente, datos, incluir_tipo=True)
    if errores:
        return JsonResponse(
            {"ok": False, "errores": errores, "mensaje": "Revisa los datos del cliente."},
            status=400,
        )
    cliente = Cliente.objects.create(**limpio)
    return JsonResponse(
        {
            "ok": True,
            "data": _serializar_cliente(cliente),
            "mensaje": "Cliente registrado correctamente.",
        },
        status=201,
    )


@require_POST
@rol_requerido(*ROLES_ESCRITURA)
def cliente_editar_json(request, pk):
    cliente = get_object_or_404(Cliente, pk=pk)
    datos = _parsear_json(request)
    if datos is None:
        return JsonResponse(
            {"ok": False, "errores": {}, "mensaje": "El cuerpo JSON no es válido."},
            status=400,
        )
    limpio, errores = _validar_tercero(Cliente, datos, instance=cliente, incluir_tipo=True)
    if errores:
        return JsonResponse(
            {"ok": False, "errores": errores, "mensaje": "Revisa los datos del cliente."},
            status=400,
        )
    for campo, valor in limpio.items():
        setattr(cliente, campo, valor)
    cliente.save()
    return JsonResponse(
        {
            "ok": True,
            "data": _serializar_cliente(cliente),
            "mensaje": "Cliente actualizado correctamente.",
        }
    )


@require_POST
@rol_requerido(*ROLES_ESCRITURA)
def cliente_estado_json(request, pk):
    cliente = get_object_or_404(Cliente, pk=pk)
    cliente.activo = not cliente.activo
    cliente.save(update_fields=["activo", "modificado"])
    estado = "activado" if cliente.activo else "desactivado"
    return JsonResponse(
        {
            "ok": True,
            "data": _serializar_cliente(cliente),
            "mensaje": f"Cliente {estado} correctamente.",
        }
    )


@require_GET
@rol_requerido(*ROLES_LECTURA)
def proveedores_datatable_json(request):
    return respuesta_datatable(
        request,
        Proveedor.objects.all(),
        columnas=("codigo", "nombre", "nit", "telefono", "ciudad", "activo"),
        campos_busqueda=("codigo", "nombre", "nit", "ci", "email", "ciudad"),
        transformar=_serializar_proveedor,
    )


@require_POST
@rol_requerido(*ROLES_ESCRITURA)
def proveedor_crear_json(request):
    datos = _parsear_json(request)
    if datos is None:
        return JsonResponse(
            {"ok": False, "errores": {}, "mensaje": "El cuerpo JSON no es válido."},
            status=400,
        )
    limpio, errores = _validar_tercero(Proveedor, datos)
    if errores:
        return JsonResponse(
            {"ok": False, "errores": errores, "mensaje": "Revisa los datos del proveedor."},
            status=400,
        )
    proveedor = Proveedor.objects.create(**limpio)
    return JsonResponse(
        {
            "ok": True,
            "data": _serializar_proveedor(proveedor),
            "mensaje": "Proveedor registrado correctamente.",
        },
        status=201,
    )


@require_POST
@rol_requerido(*ROLES_ESCRITURA)
def proveedor_editar_json(request, pk):
    proveedor = get_object_or_404(Proveedor, pk=pk)
    datos = _parsear_json(request)
    if datos is None:
        return JsonResponse(
            {"ok": False, "errores": {}, "mensaje": "El cuerpo JSON no es válido."},
            status=400,
        )
    limpio, errores = _validar_tercero(Proveedor, datos, instance=proveedor)
    if errores:
        return JsonResponse(
            {"ok": False, "errores": errores, "mensaje": "Revisa los datos del proveedor."},
            status=400,
        )
    for campo, valor in limpio.items():
        setattr(proveedor, campo, valor)
    proveedor.save()
    return JsonResponse(
        {
            "ok": True,
            "data": _serializar_proveedor(proveedor),
            "mensaje": "Proveedor actualizado correctamente.",
        }
    )


@require_POST
@rol_requerido(*ROLES_ESCRITURA)
def proveedor_estado_json(request, pk):
    proveedor = get_object_or_404(Proveedor, pk=pk)
    proveedor.activo = not proveedor.activo
    proveedor.save(update_fields=["activo", "modificado"])
    estado = "activado" if proveedor.activo else "desactivado"
    return JsonResponse(
        {
            "ok": True,
            "data": _serializar_proveedor(proveedor),
            "mensaje": f"Proveedor {estado} correctamente.",
        }
    )


@require_GET
@rol_requerido(*ROLES_LECTURA)
def terceros_opciones_json(request):
    clientes = list(
        Cliente.objects.filter(activo=True).order_by("nombre").values("id", "codigo", "nombre")
    )
    proveedores = list(
        Proveedor.objects.filter(activo=True).order_by("nombre").values("id", "codigo", "nombre")
    )
    return JsonResponse(
        {
            "ok": True,
            "data": {"clientes": clientes, "proveedores": proveedores},
            "mensaje": "",
        }
    )


@require_GET
@rol_requerido(*ROLES_LECTURA)
def cuentas_datatable_json(request):
    hoy = timezone.localdate()
    base_qs = CuentaCartera.objects.select_related("cliente", "proveedor")

    tipo = request.GET.get("tipo", "").strip()
    estado = request.GET.get("estado", "").strip()
    qs = base_qs
    if tipo in TipoCarteraChoices.values:
        qs = qs.filter(tipo=tipo)
    if estado == "vencida":
        qs = qs.filter(
            estado__in=[EstadoCarteraChoices.PENDIENTE, EstadoCarteraChoices.PARCIAL],
            fecha_vencimiento__lt=hoy,
        )
    elif estado in EstadoCarteraChoices.values:
        qs = qs.filter(estado=estado)

    resp = respuesta_datatable(
        request,
        qs,
        columnas=(
            "numero_documento",
            "tipo",
            "cliente__nombre",
            "fecha_vencimiento",
            "monto_total",
            "saldo_pendiente",
            "estado",
        ),
        campos_busqueda=(
            "numero_documento",
            "descripcion",
            "cliente__nombre",
            "proveedor__nombre",
        ),
        transformar=lambda obj: _serializar_cuenta(obj, hoy),
    )

    activas = base_qs.exclude(estado=EstadoCarteraChoices.ANULADA)
    por_cobrar = activas.filter(tipo=TipoCarteraChoices.POR_COBRAR).aggregate(
        total=Sum("saldo_pendiente")
    )["total"] or CERO
    por_pagar = activas.filter(tipo=TipoCarteraChoices.POR_PAGAR).aggregate(
        total=Sum("saldo_pendiente")
    )["total"] or CERO
    vencidas = activas.filter(
        estado__in=[EstadoCarteraChoices.PENDIENTE, EstadoCarteraChoices.PARCIAL],
        fecha_vencimiento__lt=hoy,
    ).count()
    recaudado = activas.aggregate(total=Sum("monto_pagado"))["total"] or CERO

    payload = json.loads(resp.content.decode("utf-8"))
    payload["resumen"] = {
        "por_cobrar": f"{por_cobrar:.2f}",
        "por_pagar": f"{por_pagar:.2f}",
        "vencidas": vencidas,
        "movilizado": f"{recaudado:.2f}",
    }
    return JsonResponse(payload)


@require_POST
@rol_requerido(*ROLES_ESCRITURA)
def cuenta_crear_json(request):
    datos = _parsear_json(request)
    if datos is None:
        return JsonResponse(
            {"ok": False, "errores": {}, "mensaje": "El cuerpo JSON no es válido."},
            status=400,
        )
    try:
        cuenta = crear_cuenta_cartera(datos, request.user)
    except ErrorValidacionCartera as exc:
        return JsonResponse(
            {"ok": False, "errores": exc.errores, "mensaje": exc.mensaje},
            status=400,
        )
    return JsonResponse(
        {
            "ok": True,
            "data": _serializar_cuenta(cuenta),
            "mensaje": "Cuenta de cartera registrada correctamente.",
        },
        status=201,
    )


@require_GET
@rol_requerido(*ROLES_LECTURA)
def cuenta_detalle_json(request, pk):
    cuenta = get_object_or_404(
        CuentaCartera.objects.select_related("cliente", "proveedor").prefetch_related(
            "movimientos__registrado_por",
            "movimientos__comprobante",
        ),
        pk=pk,
    )
    data = _serializar_cuenta(cuenta)
    data["movimientos"] = [
        {
            "id": mov.id,
            "fecha": mov.fecha.isoformat(),
            "monto": f"{mov.monto:.2f}",
            "metodo_pago": mov.metodo_pago,
            "metodo_pago_display": mov.get_metodo_pago_display(),
            "referencia": mov.referencia,
            "observacion": mov.observacion,
            "comprobante_id": mov.comprobante_id,
            "comprobante_numero": mov.comprobante.numero if mov.comprobante_id else "",
            "registrado_por": mov.registrado_por.get_full_name() or mov.registrado_por.username,
        }
        for mov in cuenta.movimientos.all()
    ]
    return JsonResponse({"ok": True, "data": data, "mensaje": ""})


@require_POST
@rol_requerido(*ROLES_ESCRITURA)
def cuenta_registrar_movimiento_json(request, pk):
    datos = _parsear_json(request)
    if datos is None:
        return JsonResponse(
            {"ok": False, "errores": {}, "mensaje": "El cuerpo JSON no es válido."},
            status=400,
        )
    try:
        mov = registrar_movimiento_cartera(pk, datos, request.user)
    except ErrorValidacionCartera as exc:
        return JsonResponse(
            {"ok": False, "errores": exc.errores, "mensaje": exc.mensaje},
            status=400,
        )
    cuenta = mov.cuenta
    etiqueta = "Cobro" if cuenta.tipo == TipoCarteraChoices.POR_COBRAR else "Pago"
    data = _serializar_cuenta(cuenta)
    comprobante_numero = mov.comprobante.numero if mov.comprobante_id else ""
    data["comprobante_numero"] = comprobante_numero
    mensaje = (
        f"{etiqueta} registrado correctamente (comprobante {comprobante_numero})."
        if comprobante_numero
        else f"{etiqueta} registrado correctamente."
    )
    return JsonResponse(
        {
            "ok": True,
            "data": data,
            "mensaje": mensaje,
        },
        status=201,
    )


@require_POST
@rol_requerido(*ROLES_ESCRITURA)
def cuenta_anular_json(request, pk):
    try:
        cuenta = anular_cuenta_cartera(pk, request.user)
    except ErrorValidacionCartera as exc:
        return JsonResponse(
            {"ok": False, "errores": exc.errores, "mensaje": exc.mensaje},
            status=400,
        )
    return JsonResponse(
        {
            "ok": True,
            "data": _serializar_cuenta(cuenta),
            "mensaje": "Cuenta de cartera anulada correctamente.",
        }
    )
