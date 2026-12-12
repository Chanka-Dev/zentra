from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("core.urls")),
    path("cuentas/", include(("cuentas.urls", "cuentas"), namespace="cuentas")),
    path("inventario/", include(("inventario.urls", "inventario"), namespace="inventario")),
    path("comprobantes/", include(("comprobantes.urls", "comprobantes"), namespace="comprobantes")),
    path("libros/", include(("libros.urls", "libros"), namespace="libros")),
    path("cartera/", include(("cartera.urls", "cartera"), namespace="cartera")),
    path("reportes/", include(("reportes.urls", "reportes"), namespace="reportes")),
]
