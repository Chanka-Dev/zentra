from django.contrib.auth.models import AbstractUser
from django.db import models


class Usuario(AbstractUser):
    """Usuario personalizado del sistema Contable con rol de acceso."""

    class Rol(models.TextChoices):
        ADMIN = "admin", "Administrador"
        CONTADOR = "contador", "Contador"
        CONSULTA = "consulta", "Solo consulta"

    rol = models.CharField(max_length=20, choices=Rol.choices, default=Rol.CONSULTA)


class ModeloBase(models.Model):
    """Base abstracta con marcas temporales de auditoría."""

    creado = models.DateTimeField(auto_now_add=True)
    modificado = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class InformacionEmpresa(ModeloBase):
    """Datos institucionales de la empresa que utiliza el sistema."""

    razon_social = models.CharField(max_length=180)
    nombre_comercial = models.CharField(max_length=180, blank=True)
    tipo_sociedad = models.CharField(max_length=100)
    nit = models.CharField(max_length=20, unique=True)
    actividad_economica = models.CharField(max_length=200)
    direccion = models.CharField(max_length=240)
    telefono = models.CharField(max_length=32)
    correo = models.EmailField(max_length=254)
    representante_legal = models.CharField(max_length=180)

    class Meta:
        db_table = "informacion_empresa"
        verbose_name = "información de la empresa"
        verbose_name_plural = "información de la empresa"

    def __str__(self):
        return self.nombre_comercial or self.razon_social
