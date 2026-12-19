from django.urls import path

from . import views

app_name = "operaciones"

urlpatterns = [
    # Inventario, Lotes PEPS y Kardex
    path("inventario/", views.InventarioView.as_view(), name="inventario"),
    path("inventario/resumen/", views.inventario_resumen, name="inventario_resumen"),
    path("inventario/productos/datos/", views.productos_datos, name="productos_datos"),
    path("inventario/productos/catalogo/", views.productos_catalogo, name="productos_catalogo"),
    path("inventario/productos/crear/", views.producto_crear, name="producto_crear"),
    path("inventario/productos/<int:pk>/editar/", views.producto_editar, name="producto_editar"),
    path("inventario/productos/<int:pk>/estado/", views.producto_estado, name="producto_estado"),
    path("inventario/lotes/datos/", views.lotes_datos, name="lotes_datos"),
    path("inventario/lotes/ingresar/", views.lote_ingresar, name="lote_ingresar"),
    path("inventario/lotes/<int:pk>/ajustar/", views.lote_ajustar, name="lote_ajustar"),
    path("inventario/lotes/<int:pk>/merma/", views.lote_merma, name="lote_merma"),
    path("inventario/kardex/datos/", views.kardex_datos, name="kardex_datos"),
    # Compras
    path("compras/", views.ComprasView.as_view(), name="compras"),
    path("compras/resumen/", views.compras_resumen, name="compras_resumen"),
    path("compras/datos/", views.compras_datos, name="compras_datos"),
    path("compras/crear/", views.compra_crear, name="compra_crear"),
    path("compras/<int:pk>/detalle/", views.compra_detalle, name="compra_detalle"),
    path("compras/<int:pk>/recibir/", views.compra_recibir, name="compra_recibir"),
    path("compras/<int:pk>/anular/", views.compra_anular, name="compra_anular"),
    # Punto de Venta (POS) y Ventas
    path("pos/", views.PosView.as_view(), name="pos"),
    path("ventas/datos/", views.ventas_datos, name="ventas_datos"),
    path("ventas/registrar/", views.venta_registrar, name="venta_registrar"),
    path("ventas/<int:pk>/detalle/", views.venta_detalle, name="venta_detalle"),
    path("ventas/<int:pk>/anular/", views.venta_anular, name="venta_anular"),
]
