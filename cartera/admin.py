from django.contrib import admin

from .models import Cliente, CuentaCartera, MovimientoCartera, Proveedor


@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ("codigo", "nombre", "tipo", "nit", "ciudad", "activo")
    search_fields = ("codigo", "nombre", "nit", "ci")
    list_filter = ("tipo", "activo")


@admin.register(Proveedor)
class ProveedorAdmin(admin.ModelAdmin):
    list_display = ("codigo", "nombre", "nit", "ciudad", "activo")
    search_fields = ("codigo", "nombre", "nit", "ci")
    list_filter = ("activo",)


@admin.register(CuentaCartera)
class CuentaCarteraAdmin(admin.ModelAdmin):
    list_display = (
        "numero_documento",
        "tipo",
        "fecha_emision",
        "fecha_vencimiento",
        "monto_total",
        "saldo_pendiente",
        "estado",
    )
    search_fields = ("numero_documento", "descripcion")
    list_filter = ("tipo", "estado")


@admin.register(MovimientoCartera)
class MovimientoCarteraAdmin(admin.ModelAdmin):
    list_display = ("cuenta", "fecha", "monto", "metodo_pago", "referencia", "registrado_por")
    list_filter = ("metodo_pago",)
