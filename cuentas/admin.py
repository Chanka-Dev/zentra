from django.contrib import admin

from .models import PlanCuenta


@admin.register(PlanCuenta)
class PlanCuentaAdmin(admin.ModelAdmin):
    list_display = (
        "codigo",
        "nombre",
        "tipo_cuenta",
        "subtipo",
        "nivel",
        "naturaleza",
        "acepta_movimientos",
        "activa",
    )
    list_filter = ("tipo_cuenta", "naturaleza", "nivel", "acepta_movimientos", "activa")
    search_fields = ("codigo", "nombre", "subtipo")
    ordering = ("codigo",)
