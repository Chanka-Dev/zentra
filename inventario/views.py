from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.db import transaction
from django.db.models import F, Q, Sum
from django.http import JsonResponse
from django.utils import timezone
from django.utils.dateparse import parse_date
from django.views.decorators.http import require_GET, require_POST

from core.api import errores_formulario, parsear_json
from core.datatables import respuesta_datatable
from core.exceptions import ReglaNegocioError
from core.mixins import rol_requerido

from .forms import ProductoForm
from .models import (
    EstadoLoteChoices,
    LoteInventario,
    MovimientoInventario,
    Producto,
)
from .services.inventario import InventarioService

Usuario = get_user_model()
ROLES_LECTURA = (Usuario.Rol.ADMIN, Usuario.Rol.CONTADOR, Usuario.Rol.CONSULTA)
ROLES_ESCRITURA = (Usuario.Rol.ADMIN, Usuario.Rol.CONTADOR)


def _error(mensaje, status, errores=None):
    return JsonResponse(
        {"ok": False, "errores": errores or {}, "mensaje": mensaje},
        status=status,
    )


def _serializar_producto(producto):
    return {
        "id": producto.pk,
        "codigo": producto.codigo,
        "nombre": producto.nombre,
        "descripcion": producto.descripcion,
        "categoria": producto.categoria,
        "tipo": producto.tipo,
        "tipo_display": producto.get_tipo_display(),
        "unidad_medida": producto.unidad_medida,
        "unidad_medida_display": producto.get_unidad_medida_display(),
        "precio_compra": producto.precio_compra,
        "precio_venta": producto.precio_venta,
        "stock": producto.stock,
        "stock_minimo": producto.stock_minimo,
        "requiere_lote": producto.requiere_lote,
        "dias_caducidad": producto.dias_caducidad,
        "dias_alerta_vencimiento": producto.dias_alerta_vencimiento,
        "perecedero": producto.perecedero,
        "activo": producto.activo,
        "cuenta_inventario_id": producto.cuenta_inventario_id,
        "cuenta_costo_venta_id": producto.cuenta_costo_venta_id,
        "cuenta_ingreso_id": producto.cuenta_ingreso_id,
    }


def _serializar_lote(lote):
    return {
        "id": lote.pk,
        "numero_lote": lote.numero_lote,
        "producto_id": lote.producto_id,
        "producto": lote.producto.nombre,
        "proveedor_id": lote.proveedor_id,
        "compra_id": lote.compra_id,
        "fecha_ingreso": lote.fecha_ingreso,
        "fecha_caducidad": lote.fecha_caducidad,
        "cantidad_inicial": lote.cantidad_inicial,
        "cantidad_actual": lote.cantidad_actual,
        "costo_unitario": lote.costo_unitario,
        "estado": lote.estado,
    }


@require_GET
@rol_requerido(*ROLES_LECTURA)
def productos_datos_json(request):
    queryset = Producto.objects.select_related(
        "cuenta_inventario",
        "cuenta_costo_venta",
        "cuenta_ingreso",
    )
    return respuesta_datatable(
        request,
        queryset,
        columnas=("codigo", "nombre", "categoria", "tipo", "stock", "stock_minimo", "activo"),
        campos_busqueda=("codigo", "nombre", "categoria"),
        transformar=_serializar_producto,
        filtros={"tipo": "tipo", "activo": "activo"},
    )


@require_GET
@rol_requerido(*ROLES_LECTURA)
def producto_detalle_json(request, pk):
    producto = Producto.objects.filter(pk=pk).first()
    if producto is None:
        return _error("El producto indicado no existe.", 404)
    return JsonResponse({"ok": True, "data": _serializar_producto(producto), "mensaje": ""})


@require_POST
@rol_requerido(*ROLES_ESCRITURA)
def producto_crear_json(request):
    datos = parsear_json(request)
    if datos is None:
        return _error("Cuerpo JSON inválido.", 400)
    form = ProductoForm(datos)
    if not form.is_valid():
        return _error("Revisa los datos ingresados.", 400, errores_formulario(form))
    with transaction.atomic():
        producto = form.save()
    return JsonResponse(
        {
            "ok": True,
            "data": _serializar_producto(producto),
            "mensaje": "Producto creado correctamente.",
        },
        status=201,
    )


@require_POST
@rol_requerido(*ROLES_ESCRITURA)
def producto_editar_json(request, pk):
    producto = Producto.objects.filter(pk=pk).first()
    if producto is None:
        return _error("El producto indicado no existe.", 404)
    datos = parsear_json(request)
    if datos is None:
        return _error("Cuerpo JSON inválido.", 400)
    form = ProductoForm(datos, instance=producto)
    if not form.is_valid():
        return _error("Revisa los datos ingresados.", 400, errores_formulario(form))
    with transaction.atomic():
        producto = form.save()
    return JsonResponse(
        {
            "ok": True,
            "data": _serializar_producto(producto),
            "mensaje": "Producto actualizado correctamente.",
        }
    )


@require_POST
@rol_requerido(*ROLES_ESCRITURA)
def producto_estado_json(request, pk):
    with transaction.atomic():
        producto = Producto.objects.select_for_update().filter(pk=pk).first()
        if producto is None:
            return _error("El producto indicado no existe.", 404)
        if producto.activo and producto.stock > 0:
            return _error("No se puede desactivar un producto con stock disponible.", 409)
        producto.activo = not producto.activo
        producto.save(update_fields=("activo", "modificado"))
    return JsonResponse(
        {
            "ok": True,
            "data": _serializar_producto(producto),
            "mensaje": "Producto activado correctamente."
            if producto.activo
            else "Producto desactivado correctamente.",
        }
    )


@require_GET
@rol_requerido(*ROLES_LECTURA)
def stock_producto_json(request, producto_id):
    producto = Producto.objects.filter(pk=producto_id).first()
    if producto is None:
        return _error("El producto indicado no existe.", 404)
    lotes = list(
        producto.lotes.filter(
            estado=EstadoLoteChoices.DISPONIBLE,
            cantidad_actual__gt=0,
        )
        .filter(Q(fecha_caducidad__isnull=True) | Q(fecha_caducidad__gte=timezone.localdate()))
        .order_by("fecha_ingreso", F("fecha_caducidad").asc(nulls_last=True), "pk")
    )
    cantidad = sum((lote.cantidad_actual for lote in lotes), Decimal("0.000"))
    costo_total = sum(
        (lote.cantidad_actual * lote.costo_unitario for lote in lotes),
        Decimal("0.00"),
    )
    return JsonResponse(
        {
            "ok": True,
            "data": {
                "producto_id": producto.pk,
                "nombre": producto.nombre,
                "cantidad_disponible": cantidad,
                "costo_promedio": costo_total / cantidad if cantidad else producto.precio_compra,
                "lotes": [_serializar_lote(lote) for lote in lotes],
            },
            "mensaje": "",
        }
    )


@require_GET
@rol_requerido(*ROLES_LECTURA)
def inventario_general_json(request):
    queryset = Producto.objects.annotate(
        stock_lotes=Sum(
            "lotes__cantidad_actual",
            filter=(
                Q(
                    lotes__estado=EstadoLoteChoices.DISPONIBLE,
                    lotes__cantidad_actual__gt=0,
                )
                & (
                    Q(lotes__fecha_caducidad__isnull=True)
                    | Q(lotes__fecha_caducidad__gte=timezone.localdate())
                )
            ),
        )
    ).order_by("nombre")
    productos = []
    valor_total = Decimal("0.00")
    for producto in queryset:
        cantidad = producto.stock_lotes or Decimal("0.000")
        costo = producto.precio_compra
        valor = cantidad * costo
        valor_total += valor
        productos.append(
            {
                "producto_id": producto.pk,
                "codigo": producto.codigo,
                "nombre": producto.nombre,
                "stock_disponible": cantidad,
                "stock_minimo": producto.stock_minimo,
                "bajo_stock": cantidad <= producto.stock_minimo,
                "valor_inventario": valor,
            }
        )
    return JsonResponse(
        {
            "ok": True,
            "data": {"productos": productos, "valor_total": valor_total},
            "mensaje": "",
        }
    )


@require_GET
@rol_requerido(*ROLES_LECTURA)
def inventario_bajo_stock_json(request):
    productos = Producto.objects.filter(activo=True, stock__lte=F("stock_minimo")).order_by(
        "stock", "nombre"
    )
    return JsonResponse(
        {
            "ok": True,
            "data": [_serializar_producto(producto) for producto in productos],
            "mensaje": "",
        }
    )


@require_GET
@rol_requerido(*ROLES_LECTURA)
def inventario_vencimientos_json(request):
    try:
        dias = int(request.GET.get("dias", 7))
    except (TypeError, ValueError):
        return _error("El parámetro dias debe ser un entero.", 400, {"dias": ["Valor inválido."]})
    if dias < 0:
        return _error("Los días no pueden ser negativos.", 400, {"dias": ["Valor inválido."]})
    hoy = timezone.localdate()
    lotes = LoteInventario.objects.filter(
        estado=EstadoLoteChoices.DISPONIBLE,
        cantidad_actual__gt=0,
        fecha_caducidad__range=(hoy, hoy + timedelta(days=dias)),
    ).select_related("producto")
    return JsonResponse(
        {"ok": True, "data": [_serializar_lote(lote) for lote in lotes], "mensaje": ""}
    )


@require_POST
@rol_requerido(*ROLES_ESCRITURA)
def lote_ingreso_json(request):
    datos = parsear_json(request)
    if datos is None:
        return _error("Cuerpo JSON inválido.", 400)
    try:
        fecha_ingreso = datos.get("fecha_ingreso")
        fecha_caducidad = datos.get("fecha_caducidad")
        if fecha_ingreso:
            fecha_ingreso = parse_date(fecha_ingreso)
            if fecha_ingreso is None:
                return _error("La fecha de ingreso no es válida.", 400)
        if fecha_caducidad:
            fecha_caducidad = parse_date(fecha_caducidad)
            if fecha_caducidad is None:
                return _error("La fecha de caducidad no es válida.", 400)
        lote = InventarioService().registrar_entrada(
            producto_id=datos.get("producto_id"),
            cantidad=datos.get("cantidad"),
            costo_unitario=datos.get("costo_unitario"),
            usuario=request.user,
            fecha_ingreso=fecha_ingreso,
            fecha_caducidad=fecha_caducidad,
            proveedor_id=datos.get("proveedor_id"),
        )
    except (ReglaNegocioError, TypeError, ValueError) as error:
        return _error(str(error), 400)
    lote = LoteInventario.objects.select_related("producto").get(pk=lote.pk)
    return JsonResponse(
        {
            "ok": True,
            "data": _serializar_lote(lote),
            "mensaje": "Ingreso de inventario registrado.",
        },
        status=201,
    )


@require_POST
@rol_requerido(*ROLES_ESCRITURA)
def lote_ajustar_json(request, lote_id):
    datos = parsear_json(request)
    if datos is None:
        return _error("Cuerpo JSON inválido.", 400)
    try:
        movimiento = InventarioService().ajustar_lote(
            lote_id=lote_id,
            nueva_cantidad=datos.get("nueva_cantidad"),
            motivo=datos.get("motivo"),
            usuario=request.user,
        )
    except LoteInventario.DoesNotExist:
        return _error("El lote indicado no existe.", 404)
    except (ReglaNegocioError, TypeError, ValueError) as error:
        return _error(str(error), 400)
    return JsonResponse(
        {
            "ok": True,
            "data": {"movimiento_id": movimiento.pk, "lote_id": movimiento.lote_id},
            "mensaje": "Inventario ajustado correctamente.",
        }
    )


@require_POST
@rol_requerido(*ROLES_ESCRITURA)
def lote_merma_json(request, lote_id):
    datos = parsear_json(request)
    if datos is None:
        return _error("Cuerpo JSON inválido.", 400)
    try:
        movimiento = InventarioService().registrar_merma(
            lote_id=lote_id,
            motivo=datos.get("motivo"),
            usuario=request.user,
        )
    except LoteInventario.DoesNotExist:
        return _error("El lote indicado no existe.", 404)
    except ReglaNegocioError as error:
        return _error(str(error), 400)
    return JsonResponse(
        {
            "ok": True,
            "data": {"movimiento_id": movimiento.pk, "lote_id": movimiento.lote_id},
            "mensaje": "Merma registrada correctamente.",
        }
    )


@require_GET
@rol_requerido(*ROLES_LECTURA)
def movimientos_datos_json(request):
    queryset = MovimientoInventario.objects.select_related("lote__producto", "usuario")
    return respuesta_datatable(
        request,
        queryset,
        columnas=("fecha_movimiento", "tipo_movimiento", "lote__numero_lote", "cantidad"),
        campos_busqueda=("tipo_movimiento", "lote__numero_lote", "lote__producto__nombre"),
        transformar=lambda movimiento: {
            "id": movimiento.pk,
            "fecha_movimiento": movimiento.fecha_movimiento,
            "tipo_movimiento": movimiento.tipo_movimiento,
            "lote_id": movimiento.lote_id,
            "numero_lote": movimiento.lote.numero_lote,
            "producto": movimiento.lote.producto.nombre,
            "cantidad": movimiento.cantidad,
            "costo_unitario": movimiento.costo_unitario,
            "usuario": movimiento.usuario.username,
            "observaciones": movimiento.observaciones,
        },
        filtros={"tipo": "tipo_movimiento"},
    )
