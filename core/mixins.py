from functools import wraps

from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied
from django.http import JsonResponse


def _usuario_autorizado(user, roles_permitidos):
    if not getattr(user, "is_authenticated", False):
        return False
    if getattr(user, "is_superuser", False):
        return True
    return getattr(user, "rol", None) in roles_permitidos


def _es_peticion_json(request):
    accept = request.headers.get("Accept", "")
    return (
        "application/json" in accept
        or request.headers.get("X-Requested-With") == "XMLHttpRequest"
    )


class RolRequeridoMixin(LoginRequiredMixin):
    """Restringe vistas basadas en clase a usuarios con alguno de los roles permitidos."""

    roles_permitidos = ()

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            if _es_peticion_json(request):
                return JsonResponse(
                    {
                        "ok": False,
                        "errores": {},
                        "mensaje": "Debes iniciar sesión para continuar.",
                    },
                    status=401,
                )
            return self.handle_no_permission()

        if not _usuario_autorizado(request.user, self.roles_permitidos):
            if _es_peticion_json(request):
                return JsonResponse(
                    {
                        "ok": False,
                        "errores": {},
                        "mensaje": "No tienes permisos para realizar esta acción.",
                    },
                    status=403,
                )
            raise PermissionDenied("No tienes permisos para acceder a esta sección.")

        return super().dispatch(request, *args, **kwargs)


def rol_requerido(*roles_permitidos):
    """Decorador para vistas funcionales o endpoints JSON protegidos por rol."""

    def decorador(vista_func):
        @wraps(vista_func)
        def envuelto(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return JsonResponse(
                    {
                        "ok": False,
                        "errores": {},
                        "mensaje": "Debes iniciar sesión para continuar.",
                    },
                    status=401,
                )
            if not _usuario_autorizado(request.user, roles_permitidos):
                return JsonResponse(
                    {
                        "ok": False,
                        "errores": {},
                        "mensaje": "No tienes permisos para realizar esta acción.",
                    },
                    status=403,
                )
            return vista_func(request, *args, **kwargs)

        return envuelto

    return decorador
