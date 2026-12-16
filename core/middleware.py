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
