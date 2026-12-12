from django.urls import path

from .views import (
    inventario_bajo_stock_json,
    inventario_general_json,
    inventario_vencimientos_json,
    lote_ajustar_json,
    lote_ingreso_json,
    lote_merma_json,
    movimientos_datos_json,
    producto_crear_json,
    producto_detalle_json,
    producto_editar_json,
    producto_estado_json,
    productos_datos_json,
    stock_producto_json,
)

app_name = "inventario"

urlpatterns = [
    path("productos/datos/", productos_datos_json, name="productos_datos"),
    path("productos/crear/", producto_crear_json, name="producto_crear"),
    path("productos/<int:pk>/", producto_detalle_json, name="producto_detalle"),
    path("productos/<int:pk>/editar/", producto_editar_json, name="producto_editar"),
    path("productos/<int:pk>/estado/", producto_estado_json, name="producto_estado"),
    path("stock/", inventario_general_json, name="stock_general"),
    path("stock/bajo/", inventario_bajo_stock_json, name="stock_bajo"),
    path("stock/<int:producto_id>/", stock_producto_json, name="stock_producto"),
    path("lotes/ingreso/", lote_ingreso_json, name="lote_ingreso"),
    path("lotes/<int:lote_id>/ajustar/", lote_ajustar_json, name="lote_ajustar"),
    path("lotes/<int:lote_id>/merma/", lote_merma_json, name="lote_merma"),
    path("vencimientos/", inventario_vencimientos_json, name="vencimientos"),
    path("movimientos/datos/", movimientos_datos_json, name="movimientos_datos"),
]
