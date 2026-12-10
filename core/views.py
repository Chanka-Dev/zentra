from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import TemplateView


class DashboardView(LoginRequiredMixin, TemplateView):
    """Vista principal del panel inicial del sistema Contable."""

    template_name = "core/dashboard.html"
