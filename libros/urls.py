from django.urls import path

from . import views

app_name = "libros"

urlpatterns = [
    path("api/diario/", views.diario_json, name="diario_json"),
    path("api/mayor/", views.mayor_json, name="mayor_json"),
]
