from django.urls import path

from . import views

app_name = "reportes"

urlpatterns = [
    path("api/balance-general/", views.balance_general_json, name="balance_general_json"),
    path("api/estado-resultados/", views.estado_resultados_json, name="estado_resultados_json"),
]
