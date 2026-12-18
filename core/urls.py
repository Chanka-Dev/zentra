from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path

from .forms import ZentraAuthenticationForm
from .views import (
    DashboardView,
    InformacionEmpresaView,
    UsuariosListaView,
    empresa_datos_json,
    empresa_guardar_json,
    usuario_crear_json,
    usuario_editar_json,
    usuario_estado_json,
    usuarios_datatable_json,
)

urlpatterns = [
    path("", DashboardView.as_view(), name="dashboard"),
    path("empresa/", InformacionEmpresaView.as_view(), name="empresa_info"),
    path("empresa/datos/", empresa_datos_json, name="empresa_datos"),
    path("empresa/guardar/", empresa_guardar_json, name="empresa_guardar"),
    path(
        "login/",
        LoginView.as_view(
            template_name="core/login.html",
            authentication_form=ZentraAuthenticationForm,
            redirect_authenticated_user=True,
        ),
        name="login",
    ),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("usuarios/", UsuariosListaView.as_view(), name="usuarios_lista"),
    path("usuarios/datos/", usuarios_datatable_json, name="usuarios_datos"),
    path("usuarios/crear/", usuario_crear_json, name="usuarios_crear"),
    path("usuarios/<int:pk>/editar/", usuario_editar_json, name="usuarios_editar"),
    path("usuarios/<int:pk>/estado/", usuario_estado_json, name="usuarios_estado"),
]
