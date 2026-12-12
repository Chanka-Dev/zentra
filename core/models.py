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
