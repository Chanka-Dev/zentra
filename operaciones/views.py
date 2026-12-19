import json
from datetime import date, timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.db.models import Q, Sum
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.views.decorators.http import require_GET, require_POST
from django.views.generic import TemplateView

from cartera.models import Cliente, Proveedor
from core.datatables import respuesta_datatable
from core.mixins import RolRequeridoMixin, rol_requerido

from .models import (
    Compra,
    EstadoCompraChoices,
    EstadoLoteChoices,
    LoteInventario,
    MovimientoInventario,
    Producto,
    Venta,
)
from .services import (
    CERO,
    ErrorValidacionOperacion,
    _parsear_bool,
    _parsear_decimal,
    _parsear_entero_positivo,
    _parsear_fecha,
    ajustar_lote,
    anular_compra,
    anular_venta,
    crear_compra,
    ingresar_lote,
    recibir_compra,
    registrar_merma_lote,
    registrar_venta,
    stock_disponible_producto,
    valor_inventario_producto,
)

Usuario = get_user_model()
ROLES_LECTURA = (Usuario.Rol.ADMIN, Usuario.Rol.CONTADOR, Usuario.Rol.CONSULTA)
ROLES_ESCRITURA = (Usuario.Rol.ADMIN, Usuario.Rol.CONTADOR)


def _parsear_json(request):
    try:
        datos = json.loads(request.body.decode("utf-8") or "{}")
    except (UnicodeDecodeError, json.JSONDecodeError):
        return None
    return datos if isinstance(datos, dict) else None


def _respuesta_error(errores, mensaje="Revisa los datos ingresados.", status=400):
    return JsonResponse({"ok": False, "errores": errores, "mensaje": mensaje}, status=status)


def _serializar_producto(producto: Producto, fecha_ref: date | None = None) -> dict:
    stock = stock_disponible_producto(producto, fecha_ref)
    valor = valor_inventario_producto(producto, fecha_ref)
    return {
        "id": producto.id,
        "codigo": producto.codigo,
        "nombre": producto.nombre,
        "descripcion": producto.descripcion,
        "categoria": producto.categoria,
        "unidad_medida": producto.unidad_medida,
        "precio_compra": str(producto.precio_compra),
        "precio_venta": str(producto.precio_venta),
        "stock_actual": str(stock),
        "stock_minimo": str(producto.stock_minimo),
        "bajo_stock": stock < producto.stock_minimo,
        "valor_inventario": str(valor),
        "perecedero": producto.perecedero,
        "activo": producto.activo,
    }


def _validar_producto(datos: dict, instance: Producto | None = None) -> tuple[dict, dict]:
    errores: dict[str, list[str]] = {}
    codigo = str(datos.get("codigo") or "").strip().upper()
    nombre = str(datos.get("nombre") or "").strip()
    descripcion = str(datos.get("descripcion") or "").strip()
    categoria = str(datos.get("categoria") or "General").strip() or "General"
    unidad_medida = str(datos.get("unidad_medida") or "unidad").strip() or "unidad"
    perecedero = _parsear_bool(datos.get("perecedero"), defecto=False)

    if not codigo:
        errores["codigo"] = ["Ingresa el código del producto."]
    elif len(codigo) > 30:
        errores["codigo"] = ["El código no puede exceder 30 caracteres."]
    else:
        qs = Producto.objects.filter(codigo=codigo)
        if instance is not None:
            qs = qs.exclude(pk=instance.pk)
        if qs.exists():
            errores["codigo"] = ["Ya existe un producto con ese código."]

    if not nombre:
        errores["nombre"] = ["Ingresa el nombre del producto."]
    elif len(nombre) > 180:
        errores["nombre"] = ["El nombre no puede exceder 180 caracteres."]

    if len(categoria) > 80:
        errores["categoria"] = ["La categoría no puede exceder 80 caracteres."]
    if len(unidad_medida) > 20:
        errores["unidad_medida"] = ["La unidad de medida no puede exceder 20 caracteres."]

    precio_compra_raw = datos.get("precio_compra")
    if precio_compra_raw in (None, ""):
        precio_compra = CERO
    else:
        precio_compra, err_pc = _parsear_decimal(
            precio_compra_raw, "precio de compra", permitir_cero=True
        )
        if err_pc:
            errores["precio_compra"] = [err_pc]

    precio_venta, err_pv = _parsear_decimal(datos.get("precio_venta"), "precio de venta")
    if err_pv:
        errores["precio_venta"] = [err_pv]

    stock_min_raw = datos.get("stock_minimo")
    if stock_min_raw in (None, ""):
        stock_minimo = Decimal("5.00")
    else:
        stock_minimo, err_sm = _parsear_decimal(stock_min_raw, "stock mínimo", permitir_cero=True)
        if err_sm:
            errores["stock_minimo"] = [err_sm]

    limpios = {
        "codigo": codigo,
        "nombre": nombre,
        "descripcion": descripcion,
        "categoria": categoria,
        "unidad_medida": unidad_medida,
        "precio_compra": precio_compra,
        "precio_venta": precio_venta,
        "stock_minimo": stock_minimo,
        "perecedero": perecedero,
    }
    return limpios, errores


# ==================== VISTAS HTML ====================


class InventarioView(RolRequeridoMixin, TemplateView):
    template_name = "operaciones/inventario.html"
    roles_permitidos = ROLES_LECTURA

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        usuario = self.request.user
        contexto["puede_editar"] = usuario.is_superuser or usuario.rol in ROLES_ESCRITURA
        contexto["productos_filtro"] = Producto.objects.order_by("nombre")
        contexto["proveedores"] = Proveedor.objects.filter(activo=True).order_by("nombre")
        contexto["hoy"] = timezone.localdate().isoformat()
        return contexto


class ComprasView(RolRequeridoMixin, TemplateView):
    template_name = "operaciones/compras.html"
    roles_permitidos = ROLES_LECTURA

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        usuario = self.request.user
        contexto["puede_editar"] = usuario.is_superuser or usuario.rol in ROLES_ESCRITURA
        contexto["proveedores"] = Proveedor.objects.filter(activo=True).order_by("nombre")
        contexto["hoy"] = timezone.localdate().isoformat()
        contexto["vencimiento_sugerido"] = (timezone.localdate() + timedelta(days=30)).isoformat()
        return contexto


class PosView(RolRequeridoMixin, TemplateView):
    template_name = "operaciones/pos.html"
    roles_permitidos = ROLES_LECTURA

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        usuario = self.request.user
        contexto["puede_editar"] = usuario.is_superuser or usuario.rol in ROLES_ESCRITURA
        contexto["clientes"] = Cliente.objects.filter(activo=True).order_by("nombre")
        contexto["hoy"] = timezone.localdate().isoformat()
        contexto["vencimiento_sugerido"] = (timezone.localdate() + timedelta(days=30)).isoformat()
        return contexto


# ==================== INVENTARIO API ====================


@require_GET
@rol_requerido(*ROLES_LECTURA)
def inventario_resumen(request):
    hoy = timezone.localdate()
    limite_vencer = hoy + timedelta(days=7)
    productos = list(Producto.objects.filter(activo=True))
    valor_total = CERO
    bajo_stock = 0
    for producto in productos:
        stock = stock_disponible_producto(producto, hoy)
        valor_total += valor_inventario_producto(producto, hoy)
        if stock < producto.stock_minimo:
            bajo_stock += 1

    lotes_por_vencer = LoteInventario.objects.filter(
        estado=EstadoLoteChoices.ACTIVO,
        cantidad_actual__gt=CERO,
        fecha_caducidad__gte=hoy,
        fecha_caducidad__lte=limite_vencer,
    ).count()
    lotes_vencidos = LoteInventario.objects.filter(
        estado=EstadoLoteChoices.ACTIVO,
        cantidad_actual__gt=CERO,
        fecha_caducidad__lt=hoy,
    ).count()

    return JsonResponse(
        {
            "ok": True,
            "data": {
                "productos_activos": len(productos),
                "valor_total": str(valor_total.quantize(CERO)),
                "bajo_stock": bajo_stock,
                "por_vencer": lotes_por_vencer,
                "vencidos": lotes_vencidos,
            },
            "mensaje": "",
        }
    )


@require_GET
@rol_requerido(*ROLES_LECTURA)
def productos_datos(request):
    hoy = timezone.localdate()
    queryset = Producto.objects.all()
    estado = request.GET.get("activo", "").strip()
    if estado == "1":
        queryset = queryset.filter(activo=True)
    elif estado == "0":
        queryset = queryset.filter(activo=False)
    return respuesta_datatable(
        request,
        queryset,
        columnas=("codigo", "nombre", "categoria", "precio_compra", "precio_venta", "activo"),
        campos_busqueda=("codigo", "nombre", "categoria"),
        transformar=lambda p: _serializar_producto(p, hoy),
    )


@require_GET
@rol_requerido(*ROLES_LECTURA)
def productos_catalogo(request):
    hoy = timezone.localdate()
    busqueda = request.GET.get("q", "").strip()
    queryset = Producto.objects.filter(activo=True).order_by("nombre")
    if busqueda:
        queryset = queryset.filter(
            Q(codigo__icontains=busqueda)
            | Q(nombre__icontains=busqueda)
            | Q(categoria__icontains=busqueda)
        )
    datos = [_serializar_producto(p, hoy) for p in queryset]
    return JsonResponse({"ok": True, "data": datos, "mensaje": ""})


@require_POST
@rol_requerido(*ROLES_ESCRITURA)
def producto_crear(request):
    datos = _parsear_json(request)
    if datos is None:
        return _respuesta_error({"general": ["El cuerpo JSON no es válido."]}, "JSON inválido.")
    limpios, errores = _validar_producto(datos)
    if errores:
        return _respuesta_error(errores, "Revisa los datos del producto.", status=422)
    producto = Producto.objects.create(**limpios)
    return JsonResponse(
        {
            "ok": True,
            "data": _serializar_producto(producto),
            "mensaje": f"Producto {producto.codigo} creado correctamente.",
        },
        status=201,
    )


@require_POST
@rol_requerido(*ROLES_ESCRITURA)
def producto_editar(request, pk: int):
    producto = get_object_or_404(Producto, pk=pk)
    datos = _parsear_json(request)
    if datos is None:
        return _respuesta_error({"general": ["El cuerpo JSON no es válido."]}, "JSON inválido.")
    limpios, errores = _validar_producto(datos, instance=producto)
    if errores:
        return _respuesta_error(errores, "Revisa los datos del producto.", status=422)
    for campo, valor in limpios.items():
        setattr(producto, campo, valor)
    producto.save()
    return JsonResponse(
        {
            "ok": True,
            "data": _serializar_producto(producto),
            "mensaje": f"Producto {producto.codigo} actualizado.",
        }
    )


@require_POST
@rol_requerido(*ROLES_ESCRITURA)
def producto_estado(request, pk: int):
    producto = get_object_or_404(Producto, pk=pk)
    producto.activo = not producto.activo
    producto.save(update_fields=["activo", "modificado"])
    accion = "activado" if producto.activo else "desactivado"
    return JsonResponse(
        {
            "ok": True,
            "data": _serializar_producto(producto),
            "mensaje": f"Producto {producto.codigo} {accion}.",
        }
    )


@require_GET
@rol_requerido(*ROLES_LECTURA)
def lotes_datos(request):
    hoy = timezone.localdate()
    limite_vencer = hoy + timedelta(days=7)
    queryset = LoteInventario.objects.select_related("producto", "proveedor", "compra")
    alerta = request.GET.get("alerta", "").strip()
    if alerta == "por_vencer":
        queryset = queryset.filter(
            estado=EstadoLoteChoices.ACTIVO,
            cantidad_actual__gt=CERO,
            fecha_caducidad__gte=hoy,
            fecha_caducidad__lte=limite_vencer,
        )
    elif alerta == "vencidos":
        queryset = queryset.filter(
            estado=EstadoLoteChoices.ACTIVO,
            cantidad_actual__gt=CERO,
            fecha_caducidad__lt=hoy,
        )
    elif alerta == "activos":
        queryset = queryset.filter(estado=EstadoLoteChoices.ACTIVO, cantidad_actual__gt=CERO)

    def transformar(lote: LoteInventario) -> dict:
        dias_vencer = None
        vencido = False
        por_vencer = False
        if lote.fecha_caducidad:
            dias_vencer = (lote.fecha_caducidad - hoy).days
            vencido = (
                lote.estado == EstadoLoteChoices.ACTIVO
                and lote.cantidad_actual > CERO
                and dias_vencer < 0
            )
            por_vencer = (
                lote.estado == EstadoLoteChoices.ACTIVO
                and lote.cantidad_actual > CERO
                and 0 <= dias_vencer <= 7
            )
        return {
            "id": lote.id,
            "numero_lote": lote.numero_lote,
            "producto_id": lote.producto_id,
            "producto_codigo": lote.producto.codigo,
            "producto_nombre": lote.producto.nombre,
            "proveedor_nombre": lote.proveedor.nombre if lote.proveedor else "—",
            "compra_numero": lote.compra.numero if lote.compra else "Manual",
            "cantidad_inicial": str(lote.cantidad_inicial),
            "cantidad_actual": str(lote.cantidad_actual),
            "costo_unitario": str(lote.costo_unitario),
            "fecha_ingreso": lote.fecha_ingreso.isoformat(),
            "fecha_caducidad": lote.fecha_caducidad.isoformat() if lote.fecha_caducidad else "",
            "dias_vencer": dias_vencer,
            "vencido": vencido,
            "por_vencer": por_vencer,
            "estado": lote.estado,
            "estado_label": lote.get_estado_display(),
        }

    return respuesta_datatable(
        request,
        queryset,
        columnas=(
            "numero_lote",
            "producto__nombre",
            "cantidad_actual",
            "costo_unitario",
            "fecha_ingreso",
            "fecha_caducidad",
            "estado",
        ),
        campos_busqueda=(
            "numero_lote",
            "producto__codigo",
            "producto__nombre",
            "proveedor__nombre",
        ),
        transformar=transformar,
    )


@require_POST
@rol_requerido(*ROLES_ESCRITURA)
def lote_ingresar(request):
    datos = _parsear_json(request)
    if datos is None:
        return _respuesta_error({"general": ["El cuerpo JSON no es válido."]}, "JSON inválido.")
    errores: dict[str, list[str]] = {}
    producto_id = _parsear_entero_positivo(datos.get("producto_id"))
    producto = Producto.objects.filter(pk=producto_id, activo=True).first() if producto_id else None
    if producto is None:
        errores["producto_id"] = ["Selecciona un producto activo."]

    cantidad, err_cant = _parsear_decimal(datos.get("cantidad"), "cantidad")
    if err_cant:
        errores["cantidad"] = [err_cant]

    costo_u, err_costo = _parsear_decimal(
        datos.get("costo_unitario"), "costo unitario neto", permitir_cero=True
    )
    if err_costo:
        errores["costo_unitario"] = [err_costo]

    fecha_ingreso, err_fi = _parsear_fecha(
        datos.get("fecha_ingreso") or timezone.localdate().isoformat(), "ingreso"
    )
    if err_fi:
        errores["fecha_ingreso"] = [err_fi]

    fecha_cad, err_fc = _parsear_fecha(datos.get("fecha_caducidad"), "caducidad", obligatorio=False)
    if err_fc:
        errores["fecha_caducidad"] = [err_fc]

    proveedor_id = _parsear_entero_positivo(datos.get("proveedor_id"))
    proveedor = Proveedor.objects.filter(pk=proveedor_id).first() if proveedor_id else None

    if errores:
        return _respuesta_error(errores, status=422)

    try:
        lote = ingresar_lote(
            producto=producto,
            cantidad=cantidad,
            costo_unitario_neto=costo_u,
            fecha_ingreso=fecha_ingreso,
            usuario=request.user,
            proveedor=proveedor,
            fecha_caducidad=fecha_cad,
            referencia=str(datos.get("referencia") or "ING-MANUAL").strip()[:80],
            observacion=str(datos.get("observacion") or "Ingreso manual de inventario").strip()[
                :255
            ],
        )
    except ErrorValidacionOperacion as exc:
        return _respuesta_error(exc.errores, exc.mensaje, status=exc.status)

    return JsonResponse(
        {
            "ok": True,
            "data": {"id": lote.id, "numero_lote": lote.numero_lote},
            "mensaje": f"Lote {lote.numero_lote} ingresado correctamente.",
        },
        status=201,
    )


@require_POST
@rol_requerido(*ROLES_ESCRITURA)
def lote_ajustar(request, pk: int):
    datos = _parsear_json(request)
    if datos is None:
        return _respuesta_error({"general": ["El cuerpo JSON no es válido."]}, "JSON inválido.")
    try:
        mov = ajustar_lote(pk, datos, request.user)
    except ErrorValidacionOperacion as exc:
        return _respuesta_error(exc.errores, exc.mensaje, status=exc.status)
    return JsonResponse(
        {
            "ok": True,
            "data": {"id": mov.id, "saldo_lote": str(mov.saldo_lote)},
            "mensaje": f"Ajuste registrado. Saldo actual del lote: {mov.saldo_lote:.2f}.",
        }
    )


@require_POST
@rol_requerido(*ROLES_ESCRITURA)
def lote_merma(request, pk: int):
    datos = _parsear_json(request)
    if datos is None:
        return _respuesta_error({"general": ["El cuerpo JSON no es válido."]}, "JSON inválido.")
    try:
        mov, comp = registrar_merma_lote(pk, datos, request.user)
    except ErrorValidacionOperacion as exc:
        return _respuesta_error(exc.errores, exc.mensaje, status=exc.status)
    return JsonResponse(
        {
            "ok": True,
            "data": {
                "id": mov.id,
                "comprobante_numero": comp.numero if comp else None,
            },
            "mensaje": (
                f"Merma registrada y contabilizada en {comp.numero}."
                if comp
                else "Merma registrada en Kardex."
            ),
        }
    )


@require_GET
@rol_requerido(*ROLES_LECTURA)
def kardex_datos(request):
    queryset = MovimientoInventario.objects.select_related("producto", "lote", "usuario")
    producto_id = _parsear_entero_positivo(request.GET.get("producto_id"))
    if producto_id:
        queryset = queryset.filter(producto_id=producto_id)
    tipo = request.GET.get("tipo", "").strip()
    if tipo:
        queryset = queryset.filter(tipo=tipo)
    fecha_desde = request.GET.get("fecha_desde", "").strip()
    if fecha_desde:
        queryset = queryset.filter(fecha__gte=fecha_desde)
    fecha_hasta = request.GET.get("fecha_hasta", "").strip()
    if fecha_hasta:
        queryset = queryset.filter(fecha__lte=fecha_hasta)

    def transformar(mov: MovimientoInventario) -> dict:
        return {
            "id": mov.id,
            "fecha": mov.fecha.isoformat(),
            "tipo": mov.tipo,
            "tipo_label": mov.get_tipo_display(),
            "producto": f"{mov.producto.codigo} - {mov.producto.nombre}",
            "lote": mov.lote.numero_lote,
            "cantidad": str(mov.cantidad),
            "saldo_lote": str(mov.saldo_lote),
            "costo_unitario": str(mov.costo_unitario),
            "costo_total": str(mov.costo_total),
            "referencia": mov.referencia,
            "observacion": mov.observacion,
            "usuario": mov.usuario.get_full_name() or mov.usuario.username,
        }

    return respuesta_datatable(
        request,
        queryset,
        columnas=(
            "fecha",
            "tipo",
            "producto__nombre",
            "lote__numero_lote",
            "cantidad",
            "costo_unitario",
            "costo_total",
        ),
        campos_busqueda=(
            "referencia",
            "observacion",
            "producto__codigo",
            "producto__nombre",
            "lote__numero_lote",
        ),
        transformar=transformar,
    )


# ==================== COMPRAS API ====================


@require_GET
@rol_requerido(*ROLES_LECTURA)
def compras_resumen(request):
    recibidas = Compra.objects.filter(estado=EstadoCompraChoices.RECIBIDA)
    total_comprado = recibidas.aggregate(t=Sum("total"))["t"] or CERO
    return JsonResponse(
        {
            "ok": True,
            "data": {
                "recibidas": recibidas.count(),
                "pendientes": Compra.objects.filter(estado=EstadoCompraChoices.PENDIENTE).count(),
                "total_comprado": str(total_comprado),
                "a_credito": recibidas.filter(condicion_pago="credito").count(),
            },
            "mensaje": "",
        }
    )


@require_GET
@rol_requerido(*ROLES_LECTURA)
def compras_datos(request):
    queryset = Compra.objects.select_related("proveedor", "comprobante", "cuenta_cartera")
    estado = request.GET.get("estado", "").strip()
    if estado:
        queryset = queryset.filter(estado=estado)

    def transformar(compra: Compra) -> dict:
        return {
            "id": compra.id,
            "numero": compra.numero,
            "fecha": compra.fecha.isoformat(),
            "proveedor": compra.proveedor.nombre,
            "numero_factura": compra.numero_factura or "—",
            "con_factura": compra.con_factura,
            "condicion_pago": compra.get_condicion_pago_display(),
            "total": str(compra.total),
            "estado": compra.estado,
            "estado_label": compra.get_estado_display(),
            "comprobante_numero": compra.comprobante.numero if compra.comprobante else "",
            "cartera_numero": compra.cuenta_cartera.numero_documento
            if compra.cuenta_cartera
            else "",
        }

    return respuesta_datatable(
        request,
        queryset,
        columnas=("numero", "fecha", "proveedor__nombre", "condicion_pago", "total", "estado"),
        campos_busqueda=("numero", "numero_factura", "proveedor__nombre"),
        transformar=transformar,
    )


@require_GET
@rol_requerido(*ROLES_LECTURA)
def compra_detalle(request, pk: int):
    compra = get_object_or_404(
        Compra.objects.select_related(
            "proveedor", "comprobante", "cuenta_cartera", "creado_por", "recibido_por"
        ).prefetch_related("detalles__producto", "lotes__producto"),
        pk=pk,
    )
    return JsonResponse(
        {
            "ok": True,
            "data": {
                "id": compra.id,
                "numero": compra.numero,
                "proveedor": compra.proveedor.nombre,
                "fecha": compra.fecha.isoformat(),
                "fecha_recepcion": compra.fecha_recepcion.isoformat()
                if compra.fecha_recepcion
                else "",
                "fecha_vencimiento": compra.fecha_vencimiento.isoformat()
                if compra.fecha_vencimiento
                else "",
                "numero_factura": compra.numero_factura,
                "con_factura": compra.con_factura,
                "condicion_pago": compra.get_condicion_pago_display(),
                "metodo_pago": compra.get_metodo_pago_display(),
                "subtotal_neto": str(compra.subtotal_neto),
                "credito_fiscal_iva": str(compra.credito_fiscal_iva),
                "total": str(compra.total),
                "estado": compra.estado,
                "estado_label": compra.get_estado_display(),
                "observaciones": compra.observaciones,
                "motivo_anulacion": compra.motivo_anulacion,
                "comprobante_numero": compra.comprobante.numero if compra.comprobante else "",
                "cartera_numero": compra.cuenta_cartera.numero_documento
                if compra.cuenta_cartera
                else "",
                "detalles": [
                    {
                        "producto_codigo": d.producto.codigo,
                        "producto_nombre": d.producto.nombre,
                        "cantidad": str(d.cantidad),
                        "costo_unitario": str(d.costo_unitario),
                        "costo_neto_unitario": str(d.costo_neto_unitario),
                        "subtotal": str(d.subtotal),
                        "fecha_caducidad": d.fecha_caducidad.isoformat()
                        if d.fecha_caducidad
                        else "",
                    }
                    for d in compra.detalles.all()
                ],
                "lotes": [
                    {
                        "numero_lote": lote.numero_lote,
                        "producto_codigo": lote.producto.codigo,
                        "cantidad_inicial": str(lote.cantidad_inicial),
                        "cantidad_actual": str(lote.cantidad_actual),
                        "costo_unitario": str(lote.costo_unitario),
                        "estado_label": lote.get_estado_display(),
                    }
                    for lote in compra.lotes.all()
                ],
            },
            "mensaje": "",
        }
    )


@require_POST
@rol_requerido(*ROLES_ESCRITURA)
def compra_crear(request):
    datos = _parsear_json(request)
    if datos is None:
        return _respuesta_error({"general": ["El cuerpo JSON no es válido."]}, "JSON inválido.")
    try:
        compra = crear_compra(datos, request.user)
    except ErrorValidacionOperacion as exc:
        return _respuesta_error(exc.errores, exc.mensaje, status=exc.status)
    mensaje = (
        f"Compra {compra.numero} recibida y contabilizada ({compra.comprobante.numero})."
        if compra.estado == EstadoCompraChoices.RECIBIDA and compra.comprobante
        else f"Orden de compra {compra.numero} creada. Recíbela para generar lotes y asiento."
    )
    return JsonResponse(
        {
            "ok": True,
            "data": {
                "id": compra.id,
                "numero": compra.numero,
                "estado": compra.estado,
                "comprobante_numero": compra.comprobante.numero if compra.comprobante else "",
            },
            "mensaje": mensaje,
        },
        status=201,
    )


@require_POST
@rol_requerido(*ROLES_ESCRITURA)
def compra_recibir(request, pk: int):
    datos = _parsear_json(request)
    if datos is None:
        datos = {}
    try:
        compra = recibir_compra(pk, datos, request.user)
    except ErrorValidacionOperacion as exc:
        return _respuesta_error(exc.errores, exc.mensaje, status=exc.status)
    return JsonResponse(
        {
            "ok": True,
            "data": {
                "id": compra.id,
                "numero": compra.numero,
                "comprobante_numero": compra.comprobante.numero if compra.comprobante else "",
                "cartera_numero": compra.cuenta_cartera.numero_documento
                if compra.cuenta_cartera
                else "",
            },
            "mensaje": (
                f"Compra {compra.numero} recibida. "
                f"Comprobante {compra.comprobante.numero} confirmado."
            ),
        }
    )


@require_POST
@rol_requerido(*ROLES_ESCRITURA)
def compra_anular(request, pk: int):
    datos = _parsear_json(request)
    if datos is None:
        return _respuesta_error({"general": ["El cuerpo JSON no es válido."]}, "JSON inválido.")
    try:
        compra = anular_compra(pk, datos.get("motivo", ""), request.user)
    except ErrorValidacionOperacion as exc:
        return _respuesta_error(exc.errores, exc.mensaje, status=exc.status)
    return JsonResponse(
        {
            "ok": True,
            "data": {"id": compra.id, "estado": compra.estado},
            "mensaje": f"Compra {compra.numero} anulada correctamente.",
        }
    )


# ==================== VENTAS / POS API ====================


@require_GET
@rol_requerido(*ROLES_LECTURA)
def ventas_datos(request):
    queryset = Venta.objects.select_related("cliente", "comprobante", "cuenta_cartera")
    estado = request.GET.get("estado", "").strip()
    if estado:
        queryset = queryset.filter(estado=estado)

    def transformar(venta: Venta) -> dict:
        return {
            "id": venta.id,
            "numero": venta.numero,
            "fecha": venta.fecha.isoformat(),
            "cliente": venta.cliente.nombre if venta.cliente else "Consumidor final",
            "condicion_pago": venta.get_condicion_pago_display(),
            "metodo_pago": venta.get_metodo_pago_display(),
            "con_factura": venta.con_factura,
            "total": str(venta.total),
            "costo_total_peps": str(venta.costo_total_peps),
            "estado": venta.estado,
            "estado_label": venta.get_estado_display(),
            "comprobante_numero": venta.comprobante.numero if venta.comprobante else "",
            "cartera_numero": venta.cuenta_cartera.numero_documento if venta.cuenta_cartera else "",
        }

    return respuesta_datatable(
        request,
        queryset,
        columnas=("numero", "fecha", "cliente__nombre", "condicion_pago", "total", "estado"),
        campos_busqueda=("numero", "cliente__nombre"),
        transformar=transformar,
    )


@require_GET
@rol_requerido(*ROLES_LECTURA)
def venta_detalle(request, pk: int):
    venta = get_object_or_404(
        Venta.objects.select_related("cliente", "comprobante", "cuenta_cartera").prefetch_related(
            "detalles__producto", "detalles__lote"
        ),
        pk=pk,
    )
    margen = (venta.subtotal_neto - venta.costo_total_peps).quantize(CERO)
    return JsonResponse(
        {
            "ok": True,
            "data": {
                "id": venta.id,
                "numero": venta.numero,
                "fecha": venta.fecha.isoformat(),
                "cliente": venta.cliente.nombre if venta.cliente else "Consumidor final",
                "condicion_pago": venta.get_condicion_pago_display(),
                "metodo_pago": venta.get_metodo_pago_display(),
                "con_factura": venta.con_factura,
                "subtotal_neto": str(venta.subtotal_neto),
                "debito_fiscal_iva": str(venta.debito_fiscal_iva),
                "impuesto_it": str(venta.impuesto_it),
                "total": str(venta.total),
                "costo_total_peps": str(venta.costo_total_peps),
                "margen_bruto": str(margen),
                "estado": venta.estado,
                "estado_label": venta.get_estado_display(),
                "observaciones": venta.observaciones,
                "motivo_anulacion": venta.motivo_anulacion,
                "comprobante_numero": venta.comprobante.numero if venta.comprobante else "",
                "cartera_numero": venta.cuenta_cartera.numero_documento
                if venta.cuenta_cartera
                else "",
                "detalles": [
                    {
                        "producto_codigo": d.producto.codigo,
                        "producto_nombre": d.producto.nombre,
                        "lote": d.lote.numero_lote,
                        "cantidad": str(d.cantidad),
                        "precio_unitario": str(d.precio_unitario),
                        "costo_unitario_peps": str(d.costo_unitario_peps),
                        "subtotal": str(d.subtotal),
                        "costo_total": str(d.costo_total),
                    }
                    for d in venta.detalles.all()
                ],
            },
            "mensaje": "",
        }
    )


@require_POST
@rol_requerido(*ROLES_ESCRITURA)
def venta_registrar(request):
    datos = _parsear_json(request)
    if datos is None:
        return _respuesta_error({"general": ["El cuerpo JSON no es válido."]}, "JSON inválido.")
    try:
        venta = registrar_venta(datos, request.user)
    except ErrorValidacionOperacion as exc:
        return _respuesta_error(exc.errores, exc.mensaje, status=exc.status)
    return JsonResponse(
        {
            "ok": True,
            "data": {
                "id": venta.id,
                "numero": venta.numero,
                "total": str(venta.total),
                "costo_total_peps": str(venta.costo_total_peps),
                "comprobante_numero": venta.comprobante.numero if venta.comprobante else "",
                "cartera_numero": venta.cuenta_cartera.numero_documento
                if venta.cuenta_cartera
                else "",
            },
            "mensaje": (
                f"Venta {venta.numero} registrada. "
                f"Comprobante {venta.comprobante.numero} confirmado."
            ),
        },
        status=201,
    )


@require_POST
@rol_requerido(*ROLES_ESCRITURA)
def venta_anular(request, pk: int):
    datos = _parsear_json(request)
    if datos is None:
        return _respuesta_error({"general": ["El cuerpo JSON no es válido."]}, "JSON inválido.")
    try:
        venta = anular_venta(pk, datos.get("motivo", ""), request.user)
    except ErrorValidacionOperacion as exc:
        return _respuesta_error(exc.errores, exc.mensaje, status=exc.status)
    return JsonResponse(
        {
            "ok": True,
            "data": {"id": venta.id, "estado": venta.estado},
            "mensaje": f"Venta {venta.numero} anulada. Stock devuelto a lotes originales.",
        }
    )
