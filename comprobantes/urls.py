from django.urls import path

from . import views

app_name = "comprobantes"

urlpatterns = [
    path("", views.ComprobantesView.as_view(), name="lista"),
    path("api/datatable/", views.datatable_json, name="datatable_json"),
    path("api/cuentas/", views.cuentas_json, name="cuentas_json"),
    path("api/crear/", views.crear_json, name="crear_json"),
    path("api/<int:pk>/", views.detalle_json, name="detalle_json"),
    path("api/<int:pk>/editar/", views.editar_json, name="editar_json"),
    path("api/<int:pk>/confirmar/", views.confirmar_json, name="confirmar_json"),
    path("api/<int:pk>/anular/", views.anular_json, name="anular_json"),
]
