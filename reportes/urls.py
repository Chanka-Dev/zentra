from django.urls import path

from . import views

app_name = "reportes"

urlpatterns = [
    path(
        "balance-general/",
        views.ReporteView.as_view(
            template_name="reportes/balance_general.html",
            api_url_name="balance_general_json",
        ),
        name="balance_general",
    ),
    path(
        "estado-resultados/",
        views.ReporteView.as_view(
            template_name="reportes/estado_resultados.html",
            api_url_name="estado_resultados_json",
        ),
        name="estado_resultados",
    ),
    path(
        "comprobantes/",
        views.ReporteView.as_view(
            template_name="reportes/comprobantes.html",
            api_url_name="comprobantes_json",
        ),
        name="comprobantes",
    ),
    path(
        "movimientos-cuenta/",
        views.ReporteView.as_view(
            template_name="reportes/movimientos_cuenta.html",
            api_url_name="movimientos_cuenta_json",
        ),
        name="movimientos_cuenta",
    ),
    path(
        "resumen-ingresos-gastos/",
        views.ReporteView.as_view(
            template_name="reportes/resumen_ingresos_gastos.html",
            api_url_name="resumen_ingresos_gastos_json",
        ),
        name="resumen_ingresos_gastos",
    ),
    path(
        "iva/",
        views.ReporteView.as_view(
            template_name="reportes/iva.html",
            api_url_name="iva_json",
        ),
        name="iva",
    ),
    path(
        "it/",
        views.ReporteView.as_view(
            template_name="reportes/it.html",
            api_url_name="it_json",
        ),
        name="it",
    ),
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
    path("api/iva/", views.reporte_iva_json, name="iva_json"),
    path("api/it/", views.reporte_it_json, name="it_json"),
]
