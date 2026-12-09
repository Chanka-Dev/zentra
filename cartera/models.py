from django.db import models
from django.db.models import Q

from core.models import ConTimestamps


class TipoPersonaChoices(models.TextChoices):
    PERSONA = "persona", "Persona"
    EMPRESA = "empresa", "Empresa"


class RolPersonaChoices(models.TextChoices):
    CLIENTE = "cliente", "Cliente"
    PROVEEDOR = "proveedor", "Proveedor"


class Ubicacion(models.Model):
    ciudad = models.CharField(max_length=255)
    pais = models.CharField(max_length=255, default="Bolivia")

    class Meta:
        db_table = "ubicaciones"
        constraints = [
            models.UniqueConstraint(fields=("ciudad", "pais"), name="ubicacion_ciudad_pais_unicos")
        ]

    def __str__(self):
        return f"{self.ciudad}, {self.pais}"


class Persona(ConTimestamps):
    nombre = models.CharField(max_length=255)
    tipo = models.CharField(
        max_length=10,
        choices=TipoPersonaChoices.choices,
        default=TipoPersonaChoices.PERSONA,
    )
    telefono = models.CharField(max_length=255, unique=True, null=True, blank=True)
    email = models.EmailField(max_length=255, unique=True, null=True, blank=True)
    direccion = models.TextField(null=True, blank=True)
    ubicacion = models.ForeignKey(
        Ubicacion,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
    )
    activo = models.BooleanField(default=True)
    ci = models.CharField(max_length=255, unique=True, null=True, blank=True)
    nit = models.CharField(max_length=255, null=True, blank=True)

    class Meta:
        db_table = "personas"
        constraints = [
            models.CheckConstraint(
                condition=Q(tipo__in=TipoPersonaChoices.values),
                name="persona_tipo_valido",
            )
        ]

    def __str__(self):
        return self.nombre


class PersonaRol(models.Model):
    persona = models.ForeignKey(Persona, on_delete=models.CASCADE, related_name="roles")
    rol = models.CharField(max_length=9, choices=RolPersonaChoices.choices)

    class Meta:
        db_table = "persona_roles"
        constraints = [
            models.UniqueConstraint(
                fields=("persona", "rol"),
                name="persona_rol_unico",
            ),
            models.CheckConstraint(
                condition=Q(rol__in=RolPersonaChoices.values),
                name="persona_rol_valido",
            ),
        ]