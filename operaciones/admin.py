from django.contrib import admin

from .models import (
    Compra,
    DetalleCompra,
    DetalleVenta,
    LoteInventario,
    MovimientoInventario,
    Producto,
    Venta,
)


@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = (
        "codigo",
        "nombre",
        "categoria",
        "unidad_medida",
        "precio_compra",
        "precio_venta",
        "activo",
    )
    search_fields = ("codigo", "nombre", "categoria")
    list_filter = ("activo", "perecedero", "categoria")


class DetalleCompraInline(admin.TabularInline):
    model = DetalleCompra
    extra = 0


@admin.register(Compra)
class CompraAdmin(admin.ModelAdmin):
    list_display = ("numero", "proveedor", "fecha", "condicion_pago", "total", "estado")
    list_filter = ("estado", "condicion_pago", "con_factura")
    search_fields = ("numero", "numero_factura", "proveedor__nombre")
    inlines = [DetalleCompraInline]


@admin.register(LoteInventario)
class LoteInventarioAdmin(admin.ModelAdmin):
    list_display = (
        "numero_lote",
        "producto",
        "cantidad_inicial",
        "cantidad_actual",
        "costo_unitario",
        "fecha_ingreso",
        "fecha_caducidad",
        "estado",
    )
    list_filter = ("estado",)
    search_fields = ("numero_lote", "producto__codigo", "producto__nombre")


@admin.register(MovimientoInventario)
class MovimientoInventarioAdmin(admin.ModelAdmin):
    list_display = (
        "fecha",
        "tipo",
        "producto",
        "lote",
        "cantidad",
        "saldo_lote",
        "costo_unitario",
        "referencia",
    )
    list_filter = ("tipo",)
    search_fields = ("referencia", "producto__codigo", "lote__numero_lote")


class DetalleVentaInline(admin.TabularInline):
    model = DetalleVenta
    extra = 0


@admin.register(Venta)
class VentaAdmin(admin.ModelAdmin):
    list_display = ("numero", "cliente", "fecha", "condicion_pago", "total", "estado")
    list_filter = ("estado", "condicion_pago", "con_factura")
    search_fields = ("numero", "cliente__nombre")
    inlines = [DetalleVentaInline]
