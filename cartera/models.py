
from django.db import models

from core.models import ModeloBase


class TipoClienteChoices(models.TextChoices):
    PERSONA = "persona", "Persona"
    EMPRESA = "empresa", "Empresa"


class Cliente(ModeloBase):
    codigo = models.CharField(max_length=30, unique=True)
    nombre = models.CharField(max_length=180)
    tipo = models.CharField(
        max_length=10,
        choices=TipoClienteChoices.choices,
        default=TipoClienteChoices.EMPRESA,
    )
    nit = models.CharField(max_length=20, blank=True, null=True)
    ci = models.CharField(max_length=30, blank=True, null=True, unique=True)
    telefono = models.CharField(max_length=32, blank=True, null=True, unique=True)
    email = models.EmailField(blank=True, null=True, unique=True)
    direccion = models.TextField(blank=True, default="")
    ciudad = models.CharField(max_length=100, blank=True, default="")
    pais = models.CharField(max_length=100, default="Bolivia")
    activo = models.BooleanField(default=True)

    class Meta:
        db_table = "clientes"
        ordering = ["codigo"]

    def __str__(self):
        return f"{self.codigo} - {self.nombre}"


class Proveedor(ModeloBase):
    codigo = models.CharField(max_length=30, unique=True)
    nombre = models.CharField(max_length=180)
    nit = models.CharField(max_length=20, blank=True, null=True)
    ci = models.CharField(max_length=30, blank=True, null=True, unique=True)
    telefono = models.CharField(max_length=32, blank=True, null=True)
    email = models.EmailField(blank=True, null=True, unique=True)
    direccion = models.TextField(blank=True, default="")
    ciudad = models.CharField(max_length=100, blank=True, default="")
    pais = models.CharField(max_length=100, default="Bolivia")
    activo = models.BooleanField(default=True)

    class Meta:
        db_table = "proveedores"
        ordering = ["codigo"]

    def __str__(self):
        return f"{self.codigo} - {self.nombre}"
