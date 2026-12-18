from django.db.utils import OperationalError, ProgrammingError

from .models import InformacionEmpresa


def empresa_activa(request):
    """Expone el nombre comercial de la empresa en las plantillas globales."""
    nombre = "Zentra Contable"
    try:
        empresa = InformacionEmpresa.objects.only("nombre_comercial", "razon_social").first()
        if empresa:
            nombre = empresa.nombre_comercial or empresa.razon_social or nombre
    except (OperationalError, ProgrammingError):
        pass
    return {"empresa_nombre": nombre}
