from django.urls import path

from .views import (
    cliente_crear_json,
    cliente_detalle_json,
    cliente_editar_json,
    cliente_estado_json,
    clientes_datos_json,
    proveedor_crear_json,
    proveedor_detalle_json,
    proveedor_editar_json,
    proveedor_estado_json,
    proveedores_datos_json,
)

app_name = "cartera"

urlpatterns = [
    path("clientes/datos/", clientes_datos_json, name="clientes_datos"),
    path("clientes/crear/", cliente_crear_json, name="cliente_crear"),
    path("clientes/<int:pk>/", cliente_detalle_json, name="cliente_detalle"),
    path("clientes/<int:pk>/editar/", cliente_editar_json, name="cliente_editar"),
    path("clientes/<int:pk>/estado/", cliente_estado_json, name="cliente_estado"),
    path("proveedores/datos/", proveedores_datos_json, name="proveedores_datos"),
    path("proveedores/crear/", proveedor_crear_json, name="proveedor_crear"),
    path("proveedores/<int:pk>/", proveedor_detalle_json, name="proveedor_detalle"),
    path("proveedores/<int:pk>/editar/", proveedor_editar_json, name="proveedor_editar"),
    path("proveedores/<int:pk>/estado/", proveedor_estado_json, name="proveedor_estado"),
]
