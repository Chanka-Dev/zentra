from datetime import date

from django.contrib.auth import get_user_model
from django.db import transaction
from django.http import JsonResponse
from django.views.decorators.http import require_GET, require_POST

from core.api import parsear_json
from core.datatables import respuesta_datatable
from core.exceptions import ReglaNegocioError
from core.mixins import rol_requerido
from cuentas.models import PlanCuenta, TipoCuentaChoices

from .models import (
    AsientoContable,
    CategoriaGasto,
    Compra,
    EstadoAsientoChoices,
    GastoOperativo,
    Venta,
)
from .services.contabilidad import ContabilidadService
from .services.operaciones import ComprasService, GastosService, VentasService

Usuario = get_user_model()
ROLES_LECTURA = (Usuario.Rol.ADMIN, Usuario.Rol.CONTADOR, Usuario.Rol.CONSULTA)
ROLES_ESCRITURA = (Usuario.Rol.ADMIN, Usuario.Rol.CONTADOR)


def _error(mensaje, status, errores=None):
    return JsonResponse(
        {"ok": False, "errores": errores or {}, "mensaje": mensaje},
        status=status,
    )


def _fecha(valor):
    try:
        return date.fromisoformat(valor)
    except (TypeError, ValueError):
        raise ReglaNegocioError("La fecha debe tener formato YYYY-MM-DD.") from None


def _serializar_asiento(asiento, *, incluir_detalles=False):
    data = {
        "id": asiento.pk,
        "numero_asiento": asiento.numero_asiento,
        "fecha": asiento.fecha,
        "tipo_asiento": asiento.tipo_asiento,
        "descripcion": asiento.descripcion,
        "origen": asiento.origen,
        "origen_id": asiento.origen_id,
        "estado": asiento.estado,
        "usuario": asiento.usuario.username,
    }
    if incluir_detalles:
        data["detalles"] = [
            {
                "id": detalle.pk,
                "cuenta_id": detalle.cuenta_id,
                "cuenta_codigo": detalle.cuenta.codigo,
                "cuenta_nombre": detalle.cuenta.nombre,
                "debe": detalle.debe,
                "haber": detalle.haber,
                "descripcion": detalle.descripcion,
            }
            for detalle in asiento.detalles.select_related("cuenta").order_by("pk")
        ]
    return data


def _serializar_compra(compra, *, incluir_detalles=False):
    data = {
        "id": compra.pk,
        "numero_compra": compra.numero_compra,
        "numero_factura": compra.numero_factura,
        "proveedor_id": compra.proveedor_id,
        "proveedor": compra.proveedor.nombre,
        "usuario": compra.usuario.username,
        "fecha": compra.fecha,
        "fecha_recepcion": compra.fecha_recepcion,
        "subtotal": compra.subtotal,
        "impuestos": compra.impuestos,
        "credito_fiscal": compra.credito_fiscal,
        "total": compra.total,
        "estado": compra.estado,
        "estado_contable": compra.estado_contable,
        "asiento_id": compra.asiento_id,
        "observaciones": compra.observaciones,
    }
    if incluir_detalles:
        data["detalles"] = [
            {
                "id": detalle.pk,
                "producto_id": detalle.producto_id,
                "producto": detalle.producto.nombre,
                "lote_id": detalle.lote_id,
                "cantidad": detalle.cantidad,
                "costo_unitario": detalle.costo_unitario,
                "subtotal": detalle.subtotal,
            }
            for detalle in compra.detalles.select_related("producto").order_by("pk")
        ]
    return data


def _serializar_venta(venta, *, incluir_detalles=False):
    data = {
        "id": venta.pk,
        "fecha_hora": venta.fecha_hora,
        "tipo_comprobante": venta.tipo_comprobante,
        "numero_comprobante": venta.numero_comprobante,
        "cliente_id": venta.cliente_id,
        "subtotal": venta.subtotal,
        "iva": venta.iva,
        "it": venta.it,
        "descuento": venta.descuento,
        "total": venta.total,
        "tipo_pago": venta.tipo_pago,
        "efectivo_recibido": venta.efectivo_recibido,
        "cambio": venta.cambio,
        "estado_contable": venta.estado_contable,
        "asiento_id": venta.asiento_id,
        "usuario": venta.usuario.username,
        "observaciones": venta.observaciones,
    }
    if incluir_detalles:
        data["detalles"] = [
            {
                "id": detalle.pk,
                "producto_id": detalle.producto_id,
                "producto": detalle.producto.nombre,
                "lote_id": detalle.lote_id,
                "cantidad": detalle.cantidad,
                "precio_unitario": detalle.precio_unitario,
                "costo_unitario": detalle.costo_unitario,
                "descuento_unitario": detalle.descuento_unitario,
                "subtotal": detalle.subtotal,
            }
            for detalle in venta.detalles.select_related("producto").order_by("pk")
        ]
    return data


def _serializar_gasto(gasto):
    return {
        "id": gasto.pk,
        "numero_gasto": gasto.numero_gasto,
        "categoria_gasto_id": gasto.categoria_gasto_id,
        "categoria_gasto": gasto.categoria_gasto.nombre,
        "cuenta_id": gasto.cuenta_id,
        "cuenta_codigo": gasto.cuenta.codigo,
        "descripcion": gasto.descripcion,
        "monto": gasto.monto,
        "fecha_gasto": gasto.fecha_gasto,
        "proveedor_id": gasto.proveedor_id,
        "tipo_comprobante": gasto.tipo_comprobante,
        "estado": gasto.estado,
        "estado_contable": gasto.estado_contable,
        "asiento_id": gasto.asiento_id,
    }


@require_GET
@rol_requerido(*ROLES_LECTURA)
def asientos_datos_json(request):
    return respuesta_datatable(
        request,
        AsientoContable.objects.select_related("usuario"),
        columnas=("fecha", "numero_asiento", "tipo_asiento", "descripcion", "estado"),
        campos_busqueda=("numero_asiento", "descripcion", "origen"),
        transformar=_serializar_asiento,
        filtros={"estado": "estado", "tipo": "tipo_asiento"},
    )


@require_GET
@rol_requerido(*ROLES_LECTURA)
def asiento_detalle_json(request, pk):
    asiento = AsientoContable.objects.select_related("usuario").filter(pk=pk).first()
    if asiento is None:
        return _error("El asiento indicado no existe.", 404)
    return JsonResponse(
        {"ok": True, "data": _serializar_asiento(asiento, incluir_detalles=True), "mensaje": ""}
    )


@require_POST
@rol_requerido(*ROLES_ESCRITURA)
def asiento_crear_json(request):
    datos = parsear_json(request)
    if datos is None:
        return _error("Cuerpo JSON inválido.", 400)
    try:
        asiento = ContabilidadService().crear_asiento(
            fecha=_fecha(datos.get("fecha")),
            descripcion=datos.get("descripcion", ""),
            usuario=request.user,
            lineas=datos.get("detalles"),
            contabilizado=False,
            tipo=datos.get("tipo_asiento", "diario"),
        )
    except (ReglaNegocioError, TypeError, ValueError, KeyError) as error:
        return _error(str(error), 400)
    return JsonResponse(
        {
            "ok": True,
            "data": _serializar_asiento(asiento, incluir_detalles=True),
            "mensaje": "Asiento creado como borrador.",
        },
        status=201,
    )


@require_POST
@rol_requerido(*ROLES_ESCRITURA)
def asiento_editar_json(request, pk):
    datos = parsear_json(request)
    if datos is None:
        return _error("Cuerpo JSON inválido.", 400)
    with transaction.atomic():
        asiento = AsientoContable.objects.select_for_update().filter(pk=pk).first()
        if asiento is None:
            return _error("El asiento indicado no existe.", 404)
        if asiento.estado != EstadoAsientoChoices.PENDIENTE or asiento.origen:
            return _error("Solo se pueden editar asientos manuales pendientes.", 409)
        try:
            nuevo = ContabilidadService().crear_asiento(
                fecha=_fecha(datos.get("fecha")),
                descripcion=datos.get("descripcion", ""),
                usuario=request.user,
                lineas=datos.get("detalles"),
                contabilizado=False,
                tipo=datos.get("tipo_asiento", "diario"),
            )
        except (ReglaNegocioError, TypeError, ValueError, KeyError) as error:
            return _error(str(error), 400)
        asiento.estado = EstadoAsientoChoices.ANULADO
        asiento.save(update_fields=("estado", "modificado"))
    return JsonResponse(
        {
            "ok": True,
            "data": _serializar_asiento(nuevo, incluir_detalles=True),
            "mensaje": "El borrador anterior fue reemplazado.",
        }
    )


@require_POST
@rol_requerido(*ROLES_ESCRITURA)
def asiento_contabilizar_json(request, pk):
    try:
        asiento = ContabilidadService().contabilizar_asiento(pk)
    except AsientoContable.DoesNotExist:
        return _error("El asiento indicado no existe.", 404)
    except ReglaNegocioError as error:
        return _error(str(error), 409)
    asiento = AsientoContable.objects.select_related("usuario").get(pk=asiento.pk)
    return JsonResponse(
        {"ok": True, "data": _serializar_asiento(asiento), "mensaje": "Asiento contabilizado."}
    )


@require_POST
@rol_requerido(*ROLES_ESCRITURA)
def asiento_anular_json(request, pk):
    with transaction.atomic():
        asiento = AsientoContable.objects.select_for_update().filter(pk=pk).first()
        if asiento is None:
            return _error("El asiento indicado no existe.", 404)
        if asiento.estado != EstadoAsientoChoices.PENDIENTE or asiento.origen:
            return _error("Solo se pueden anular asientos manuales pendientes.", 409)
        asiento.estado = EstadoAsientoChoices.ANULADO
        asiento.save(update_fields=("estado", "modificado"))
    return JsonResponse(
        {"ok": True, "data": _serializar_asiento(asiento), "mensaje": "Asiento anulado."}
    )


@require_GET
@rol_requerido(*ROLES_LECTURA)
def compras_datos_json(request):
    return respuesta_datatable(
        request,
        Compra.objects.select_related("proveedor", "usuario"),
        columnas=("fecha", "numero_compra", "proveedor__nombre", "total", "estado"),
        campos_busqueda=("numero_compra", "numero_factura", "proveedor__nombre"),
        transformar=_serializar_compra,
        filtros={"estado": "estado"},
    )


@require_GET
@rol_requerido(*ROLES_LECTURA)
def compra_detalle_json(request, pk):
    compra = Compra.objects.select_related("proveedor", "usuario").filter(pk=pk).first()
    if compra is None:
        return _error("La compra indicada no existe.", 404)
    return JsonResponse(
        {"ok": True, "data": _serializar_compra(compra, incluir_detalles=True), "mensaje": ""}
    )


@require_POST
@rol_requerido(*ROLES_ESCRITURA)
def compra_editar_json(request, pk):
    datos = parsear_json(request)
    if datos is None:
        return _error("Cuerpo JSON inválido.", 400)
    try:
        compra = ComprasService().actualizar_compra(
            pk,
            proveedor_id=datos.get("proveedor_id"),
            fecha=datos.get("fecha"),
            detalles=datos.get("detalles"),
            impuestos=datos.get("impuestos", 0),
            numero_factura=datos.get("numero_factura"),
            observaciones=datos.get("observaciones"),
        )
    except Compra.DoesNotExist:
        return _error("La compra indicada no existe.", 404)
    except ReglaNegocioError as error:
        return _error(str(error), 409 if "pendientes" in str(error) else 400)
    compra = Compra.objects.select_related("proveedor", "usuario").get(pk=compra.pk)
    return JsonResponse(
        {
            "ok": True,
            "data": _serializar_compra(compra, incluir_detalles=True),
            "mensaje": "Compra pendiente actualizada.",
        }
    )


@require_POST
@rol_requerido(*ROLES_ESCRITURA)
def compra_crear_json(request):
    datos = parsear_json(request)
    if datos is None:
        return _error("Cuerpo JSON inválido.", 400)
    try:
        compra = ComprasService().crear_compra(
            proveedor_id=datos.get("proveedor_id"),
            fecha=datos.get("fecha"),
            usuario=request.user,
            detalles=datos.get("detalles"),
            impuestos=datos.get("impuestos", 0),
            numero_factura=datos.get("numero_factura"),
            observaciones=datos.get("observaciones"),
        )
    except (ReglaNegocioError, TypeError, ValueError) as error:
        return _error(str(error), 400)
    compra = Compra.objects.select_related("proveedor", "usuario").get(pk=compra.pk)
    return JsonResponse(
        {
            "ok": True,
            "data": _serializar_compra(compra, incluir_detalles=True),
            "mensaje": "Compra creada como pendiente de recepción.",
        },
        status=201,
    )


@require_POST
@rol_requerido(*ROLES_ESCRITURA)
def compra_recibir_json(request, pk):
    datos = parsear_json(request)
    if datos is None:
        return _error("Cuerpo JSON inválido.", 400)
    try:
        compra = ComprasService().recibir_compra(
            compra_id=pk,
            usuario=request.user,
            fecha_recepcion=datos.get("fecha_recepcion"),
            caducidades=datos.get("caducidades"),
        )
    except Compra.DoesNotExist:
        return _error("La compra indicada no existe.", 404)
    except (ReglaNegocioError, TypeError, ValueError) as error:
        return _error(str(error), 400)
    compra = Compra.objects.select_related("proveedor", "usuario").get(pk=compra.pk)
    return JsonResponse(
        {
            "ok": True,
            "data": _serializar_compra(compra),
            "mensaje": "Compra recibida y contabilizada.",
        }
    )


@require_POST
@rol_requerido(*ROLES_ESCRITURA)
def compra_cancelar_json(request, pk):
    try:
        compra = ComprasService().cancelar_compra(pk)
    except Compra.DoesNotExist:
        return _error("La compra indicada no existe.", 404)
    except ReglaNegocioError as error:
        return _error(str(error), 409)
    compra = Compra.objects.select_related("proveedor", "usuario").get(pk=compra.pk)
    return JsonResponse(
        {"ok": True, "data": _serializar_compra(compra), "mensaje": "Compra cancelada."}
    )


@require_GET
@rol_requerido(*ROLES_LECTURA)
def ventas_datos_json(request):
    return respuesta_datatable(
        request,
        Venta.objects.select_related("cliente", "usuario"),
        columnas=("fecha_hora", "numero_comprobante", "tipo_pago", "subtotal", "total"),
        campos_busqueda=("numero_comprobante", "observaciones", "cliente__nombre"),
        transformar=_serializar_venta,
        filtros={"estado_contable": "estado_contable", "tipo_pago": "tipo_pago"},
    )


@require_GET
@rol_requerido(*ROLES_LECTURA)
def venta_detalle_json(request, pk):
    venta = Venta.objects.select_related("cliente", "usuario").filter(pk=pk).first()
    if venta is None:
        return _error("La venta indicada no existe.", 404)
    return JsonResponse(
        {"ok": True, "data": _serializar_venta(venta, incluir_detalles=True), "mensaje": ""}
    )


@require_POST
@rol_requerido(*ROLES_ESCRITURA)
def venta_crear_json(request):
    datos = parsear_json(request)
    if datos is None:
        return _error("Cuerpo JSON inválido.", 400)
    try:
        venta = VentasService().registrar_venta(
            items=datos.get("detalles"),
            usuario=request.user,
            tipo_pago=datos.get("tipo_pago", "efectivo"),
            efectivo_recibido=datos.get("efectivo_recibido"),
            cliente_id=datos.get("cliente_id"),
            tipo_comprobante=datos.get("tipo_comprobante", "factura"),
            observaciones=datos.get("observaciones"),
        )
    except (ReglaNegocioError, TypeError, ValueError, KeyError) as error:
        return _error(str(error), 409 if "Stock insuficiente" in str(error) else 400)
    venta = Venta.objects.select_related("cliente", "usuario").get(pk=venta.pk)
    return JsonResponse(
        {
            "ok": True,
            "data": _serializar_venta(venta, incluir_detalles=True),
            "mensaje": "Venta registrada y contabilizada.",
        },
        status=201,
    )


@require_POST
@rol_requerido(*ROLES_ESCRITURA)
def venta_anular_json(request, pk):
    try:
        venta = VentasService().anular_venta(pk, request.user)
    except Venta.DoesNotExist:
        return _error("La venta indicada no existe.", 404)
    except ReglaNegocioError as error:
        return _error(str(error), 409)
    venta = Venta.objects.select_related("cliente", "usuario").get(pk=venta.pk)
    return JsonResponse({"ok": True, "data": _serializar_venta(venta), "mensaje": "Venta anulada."})


@require_GET
@rol_requerido(*ROLES_LECTURA)
def categorias_gasto_datos_json(request):
    return respuesta_datatable(
        request,
        CategoriaGasto.objects.select_related("cuenta"),
        columnas=("nombre", "activa", "cuenta__codigo"),
        campos_busqueda=("nombre", "cuenta__codigo", "cuenta__nombre"),
        transformar=lambda categoria: {
            "id": categoria.pk,
            "nombre": categoria.nombre,
            "activa": categoria.activa,
            "cuenta_id": categoria.cuenta_id,
            "cuenta_codigo": categoria.cuenta.codigo if categoria.cuenta_id else None,
        },
        filtros={"activa": "activa"},
    )


@require_POST
@rol_requerido(*ROLES_ESCRITURA)
def categoria_gasto_crear_json(request):
    datos = parsear_json(request)
    if datos is None:
        return _error("Cuerpo JSON inválido.", 400)
    nombre = datos.get("nombre")
    if not isinstance(nombre, str):
        return _error("El nombre es obligatorio y debe ser texto.", 400)
    nombre = nombre.strip()
    if CategoriaGasto.objects.filter(nombre__iexact=nombre).exists():
        return _error("Ya existe una categoría con ese nombre.", 409)
    cuenta_id = datos.get("cuenta_id")
    if not nombre or len(nombre) > 255:
        return _error("El nombre es obligatorio y debe tener hasta 255 caracteres.", 400)
    cuenta = None
    if cuenta_id not in (None, ""):
        try:
            cuenta_id = int(cuenta_id)
        except (TypeError, ValueError):
            return _error("El identificador de cuenta no es válido.", 400)
        cuenta = PlanCuenta.objects.filter(
            pk=cuenta_id,
            activa=True,
            acepta_movimientos=True,
            tipo_cuenta=TipoCuentaChoices.GASTO,
        ).first()
        if cuenta is None:
            return _error("La cuenta no existe o no es una cuenta de gasto válida.", 400)
    categoria = CategoriaGasto.objects.create(nombre=nombre, cuenta=cuenta)
    return JsonResponse(
        {
            "ok": True,
            "data": {
                "id": categoria.pk,
                "nombre": categoria.nombre,
                "cuenta_id": categoria.cuenta_id,
            },
            "mensaje": "Categoría creada correctamente.",
        },
        status=201,
    )


@require_POST
@rol_requerido(*ROLES_ESCRITURA)
def categoria_gasto_editar_json(request, pk):
    datos = parsear_json(request)
    if datos is None:
        return _error("Cuerpo JSON inválido.", 400)
    categoria = CategoriaGasto.objects.filter(pk=pk).first()
    if categoria is None:
        return _error("La categoría indicada no existe.", 404)
    nombre = datos.get("nombre")
    if not isinstance(nombre, str):
        return _error("El nombre es obligatorio y debe ser texto.", 400)
    nombre = nombre.strip()
    if not nombre or len(nombre) > 255:
        return _error("El nombre es obligatorio y debe tener hasta 255 caracteres.", 400)
    if CategoriaGasto.objects.filter(nombre__iexact=nombre).exclude(pk=pk).exists():
        return _error("Ya existe una categoría con ese nombre.", 409)
    cuenta_id = datos.get("cuenta_id")
    cuenta = None
    if cuenta_id not in (None, ""):
        try:
            cuenta_id = int(cuenta_id)
        except (TypeError, ValueError):
            return _error("El identificador de cuenta no es válido.", 400)
        cuenta = PlanCuenta.objects.filter(
            pk=cuenta_id,
            activa=True,
            acepta_movimientos=True,
            tipo_cuenta=TipoCuentaChoices.GASTO,
        ).first()
        if cuenta is None:
            return _error("La cuenta no existe o no es una cuenta de gasto válida.", 400)
    categoria.nombre = nombre
    categoria.cuenta = cuenta
    categoria.save(update_fields=("nombre", "cuenta", "modificado"))
    return JsonResponse(
        {
            "ok": True,
            "data": {
                "id": categoria.pk,
                "nombre": categoria.nombre,
                "cuenta_id": categoria.cuenta_id,
            },
            "mensaje": "Categoría actualizada correctamente.",
        }
    )


@require_POST
@rol_requerido(*ROLES_ESCRITURA)
def categoria_gasto_estado_json(request, pk):
    with transaction.atomic():
        categoria = CategoriaGasto.objects.select_for_update().filter(pk=pk).first()
        if categoria is None:
            return _error("La categoría indicada no existe.", 404)
        categoria.activa = not categoria.activa
        categoria.save(update_fields=("activa", "modificado"))
    return JsonResponse(
        {
            "ok": True,
            "data": {"id": categoria.pk, "nombre": categoria.nombre, "activa": categoria.activa},
            "mensaje": "Categoría activada." if categoria.activa else "Categoría desactivada.",
        }
    )


@require_GET
@rol_requerido(*ROLES_LECTURA)
def gastos_datos_json(request):
    return respuesta_datatable(
        request,
        GastoOperativo.objects.select_related("categoria_gasto", "cuenta", "proveedor"),
        columnas=(
            "fecha_gasto",
            "numero_gasto",
            "categoria_gasto__nombre",
            "descripcion",
            "monto",
            "estado",
        ),
        campos_busqueda=("numero_gasto", "categoria_gasto__nombre", "descripcion"),
        transformar=_serializar_gasto,
        filtros={"estado": "estado", "estado_contable": "estado_contable"},
        totales={"monto": "monto"},
    )


@require_GET
@rol_requerido(*ROLES_LECTURA)
def gasto_detalle_json(request, pk):
    gasto = (
        GastoOperativo.objects.select_related("categoria_gasto", "cuenta", "proveedor")
        .filter(pk=pk)
        .first()
    )
    if gasto is None:
        return _error("El gasto indicado no existe.", 404)
    return JsonResponse({"ok": True, "data": _serializar_gasto(gasto), "mensaje": ""})


@require_POST
@rol_requerido(*ROLES_ESCRITURA)
def gasto_crear_json(request):
    datos = parsear_json(request)
    if datos is None:
        return _error("Cuerpo JSON inválido.", 400)
    try:
        gasto = GastosService().crear_gasto(
            categoria_gasto_id=datos.get("categoria_gasto_id"),
            descripcion=datos.get("descripcion"),
            monto=datos.get("monto"),
            fecha_gasto=datos.get("fecha_gasto"),
            usuario=request.user,
            proveedor_id=datos.get("proveedor_id"),
            tipo_comprobante=datos.get("tipo_comprobante"),
        )
    except (ReglaNegocioError, TypeError, ValueError) as error:
        return _error(str(error), 400)
    gasto = GastoOperativo.objects.select_related("categoria_gasto", "cuenta", "proveedor").get(
        pk=gasto.pk
    )
    return JsonResponse(
        {"ok": True, "data": _serializar_gasto(gasto), "mensaje": "Gasto creado como pendiente."},
        status=201,
    )


@require_POST
@rol_requerido(*ROLES_ESCRITURA)
def gasto_editar_json(request, pk):
    datos = parsear_json(request)
    if datos is None:
        return _error("Cuerpo JSON inválido.", 400)
    try:
        gasto = GastosService().actualizar_gasto(
            pk,
            categoria_gasto_id=datos.get("categoria_gasto_id"),
            descripcion=datos.get("descripcion"),
            monto=datos.get("monto"),
            fecha_gasto=datos.get("fecha_gasto"),
            proveedor_id=datos.get("proveedor_id"),
            tipo_comprobante=datos.get("tipo_comprobante"),
        )
    except GastoOperativo.DoesNotExist:
        return _error("El gasto indicado no existe.", 404)
    except ReglaNegocioError as error:
        return _error(str(error), 409 if "pendientes" in str(error) else 400)
    gasto = GastoOperativo.objects.select_related("categoria_gasto", "cuenta", "proveedor").get(
        pk=gasto.pk
    )
    return JsonResponse(
        {"ok": True, "data": _serializar_gasto(gasto), "mensaje": "Gasto pendiente actualizado."}
    )


@require_POST
@rol_requerido(*ROLES_ESCRITURA)
def gasto_pagar_json(request, pk):
    try:
        gasto = GastosService().pagar_gasto(pk, request.user)
    except GastoOperativo.DoesNotExist:
        return _error("El gasto indicado no existe.", 404)
    except ReglaNegocioError as error:
        return _error(str(error), 409)
    gasto = GastoOperativo.objects.select_related("categoria_gasto", "cuenta", "proveedor").get(
        pk=gasto.pk
    )
    return JsonResponse(
        {"ok": True, "data": _serializar_gasto(gasto), "mensaje": "Gasto pagado y contabilizado."}
    )


@require_POST
@rol_requerido(*ROLES_ESCRITURA)
def gasto_cancelar_json(request, pk):
    try:
        gasto = GastosService().cancelar_gasto(pk)
    except GastoOperativo.DoesNotExist:
        return _error("El gasto indicado no existe.", 404)
    except ReglaNegocioError as error:
        return _error(str(error), 409)
    gasto = GastoOperativo.objects.select_related("categoria_gasto", "cuenta", "proveedor").get(
        pk=gasto.pk
    )
    return JsonResponse(
        {"ok": True, "data": _serializar_gasto(gasto), "mensaje": "Gasto cancelado."}
    )
