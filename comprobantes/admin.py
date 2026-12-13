from django.contrib import admin

from .models import Comprobante, ComprobanteLinea


class ComprobanteLineaInline(admin.TabularInline):
    model = ComprobanteLinea
    extra = 0
    fields = ("orden", "cuenta", "descripcion", "debe", "haber")


@admin.register(Comprobante)
class ComprobanteAdmin(admin.ModelAdmin):
    list_display = ("numero", "tipo", "fecha", "concepto", "estado", "total_debe", "total_haber")
    list_filter = ("tipo", "estado", "gestion")
    search_fields = ("numero", "concepto", "referencia")
    readonly_fields = (
        "numero",
        "correlativo",
        "gestion",
        "total_debe",
        "total_haber",
        "creado_por",
        "confirmado_por",
        "fecha_confirmacion",
        "anulado_por",
        "fecha_anulacion",
        "creado",
        "modificado",
    )
    inlines = (ComprobanteLineaInline,)

    def has_delete_permission(self, request, obj=None):
        return False
