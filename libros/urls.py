from django.urls import path

from . import views

app_name = "libros"

urlpatterns = [
    path("diario/", views.LibroDiarioView.as_view(), name="diario"),
    path("mayor/", views.LibroMayorView.as_view(), name="mayor"),
    path("api/diario/", views.diario_json, name="diario_json"),
    path("api/mayor/", views.mayor_json, name="mayor_json"),
]
