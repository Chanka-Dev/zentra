import logging

from django.conf import settings
from django.core.exceptions import PermissionDenied, SuspiciousOperation
from django.http import Http404, HttpResponseNotFound
from django.template.loader import render_to_string

logger = logging.getLogger("django.request")


class SecurityHeadersMiddleware:
    """Agrega cabeceras HTTP defensivas (CSP, Permissions-Policy y Referrer-Policy)."""

    CSP_POLICY = (
        "default-src 'self'; "
        "script-src 'self'; "
        "style-src 'self'; "
        "img-src 'self' data:; "
        "font-src 'self'; "
        "object-src 'none'; "
        "frame-ancestors 'none'; "
        "base-uri 'self'; "
        "form-action 'self'"
    )

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        response["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
        response["Referrer-Policy"] = "same-origin"

        # El admin de Django utiliza scripts/estilos propios en línea; la app usa CSP estricto.
        es_admin = request.path_info.startswith("/admin/")
        if not es_admin and "Content-Security-Policy" not in response:
            response["Content-Security-Policy"] = self.CSP_POLICY

        return response


class PaginasErrorMiddleware:
    """Muestra 404.html y 500.html propios incluso con DEBUG=True.

    Con DEBUG=True Django usa sus páginas técnicas. Este middleware las
    reemplaza en desarrollo; la traza del error sigue saliendo en la consola
    del servidor. Con DEBUG=False no hace nada (Django ya usa tus plantillas).
    """

    EXCLUIR = ("/admin/", "/static/")

    def __init__(self, get_response):
        self.get_response = get_response

    def _aplica(self, request):
        return settings.DEBUG and not request.path_info.startswith(self.EXCLUIR)

    def __call__(self, request):
        response = self.get_response(request)
        if (
            response.status_code == 404
            and self._aplica(request)
            and b"<title>Page not found at" in response.content
        ):
            html = render_to_string("404.html", {"request_path": request.path})
            return HttpResponseNotFound(html)
        return response

    def process_exception(self, request, exception):
        if not self._aplica(request):
            return None
        if isinstance(exception, (Http404, PermissionDenied, SuspiciousOperation)):
            return None
        logger.error(
            "Error interno en %s", request.path, exc_info=exception
        )
        from .views import server_error

        return server_error(request)
