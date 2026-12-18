from django.urls import path

from . import views

app_name = "reportes"

urlpatterns = [
    path("api/balance-general/", views.balance_general_json, name="balance_general_json"),
    path("api/estado-resultados/", views.estado_resultados_json, name="estado_resultados_json"),
    path("api/comprobantes/", views.reporte_comprobantes_json, name="comprobantes_json"),
    path(
        "api/movimientos-cuenta/",
        views.movimientos_cuenta_json,
        name="movimientos_cuenta_json",
    ),
    path(
        "api/resumen-ingresos-gastos/",
        views.resumen_ingresos_gastos_json,
        name="resumen_ingresos_gastos_json",
    ),
]
