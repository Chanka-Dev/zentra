from django.urls import path

from .views import (
    PlanCuentasView,
    plan_cuenta_crear_json,
    plan_cuenta_detalle_json,
    plan_cuenta_editar_json,
    plan_cuenta_estado_json,
    plan_cuentas_datos_json,
)

app_name = "cuentas"

urlpatterns = [
    path("plan-cuentas/", PlanCuentasView.as_view(), name="plan_cuentas"),
    path("plan-cuentas/datos/", plan_cuentas_datos_json, name="plan_cuentas_datos"),
    path("plan-cuentas/crear/", plan_cuenta_crear_json, name="plan_cuenta_crear"),
    path("plan-cuentas/<int:pk>/", plan_cuenta_detalle_json, name="plan_cuenta_detalle"),
    path("plan-cuentas/<int:pk>/editar/", plan_cuenta_editar_json, name="plan_cuenta_editar"),
    path("plan-cuentas/<int:pk>/estado/", plan_cuenta_estado_json, name="plan_cuenta_estado"),
]
