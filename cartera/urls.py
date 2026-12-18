from django.urls import path

from . import views

app_name = "cartera"

urlpatterns = [
    path("terceros/", views.TercerosView.as_view(), name="terceros"),
    path("cuentas/", views.CuentasCarteraView.as_view(), name="cuentas"),
    path(
        "api/clientes/datatable/",
        views.clientes_datatable_json,
        name="clientes_datatable",
    ),
    path("api/clientes/crear/", views.cliente_crear_json, name="cliente_crear"),
    path("api/clientes/<int:pk>/editar/", views.cliente_editar_json, name="cliente_editar"),
    path("api/clientes/<int:pk>/estado/", views.cliente_estado_json, name="cliente_estado"),
    path(
        "api/proveedores/datatable/",
        views.proveedores_datatable_json,
        name="proveedores_datatable",
    ),
    path("api/proveedores/crear/", views.proveedor_crear_json, name="proveedor_crear"),
    path(
        "api/proveedores/<int:pk>/editar/",
        views.proveedor_editar_json,
        name="proveedor_editar",
    ),
    path(
        "api/proveedores/<int:pk>/estado/",
        views.proveedor_estado_json,
        name="proveedor_estado",
    ),
    path("api/terceros/opciones/", views.terceros_opciones_json, name="terceros_opciones"),
    path("api/cuentas/datatable/", views.cuentas_datatable_json, name="cuentas_datatable"),
    path("api/cuentas/crear/", views.cuenta_crear_json, name="cuenta_crear"),
    path("api/cuentas/<int:pk>/", views.cuenta_detalle_json, name="cuenta_detalle"),
    path(
        "api/cuentas/<int:pk>/movimientos/",
        views.cuenta_registrar_movimiento_json,
        name="cuenta_registrar_movimiento",
    ),
    path("api/cuentas/<int:pk>/anular/", views.cuenta_anular_json, name="cuenta_anular"),
]
