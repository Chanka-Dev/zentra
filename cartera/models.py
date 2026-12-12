from django.db import models
from django.db.models import Q

from core.models import ModeloBase


class TipoPersonaChoices(models.TextChoices):
    PERSONA = "persona", "Persona"
    EMPRESA = "empresa", "Empresa"


class PersonaBase(ModeloBase):
    nombre = models.CharField(max_length=255)
    nit = models.CharField(max_length=50, null=True, blank=True)
    ci = models.CharField(max_length=50, null=True, blank=True, unique=True)
    telefono = models.CharField(max_length=50, null=True, blank=True, unique=True)
    email = models.EmailField(max_length=255, null=True, blank=True, unique=True)
    direccion = models.TextField(null=True, blank=True)
    ciudad = models.CharField(max_length=100, null=True, blank=True)
    pais = models.CharField(max_length=100, default="Bolivia")
    activo = models.BooleanField(default=True)

    class Meta:
        abstract = True
        ordering = ("nombre",)

    def __str__(self):
        return self.nombre


class Cliente(PersonaBase):
    tipo = models.CharField(
        max_length=10,
        choices=TipoPersonaChoices.choices,
        default=TipoPersonaChoices.PERSONA,
    )

    class Meta(PersonaBase.Meta):
        db_table = "clientes"
        constraints = [
            models.CheckConstraint(
                condition=Q(tipo__in=TipoPersonaChoices.values),
                name="cliente_tipo_valido",
            )
        ]


class Proveedor(PersonaBase):
    class Meta(PersonaBase.Meta):
        db_table = "proveedores"
