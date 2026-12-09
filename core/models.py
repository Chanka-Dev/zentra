from django.db import models
from django.db.models import Q


class RolUsuarioChoices(models.TextChoices):
    ADMINISTRADOR = "administrador", "Administrador"
    EMPLEADO = "empleado", "Empleado"


class ConTimestamps(models.Model):
    created_at = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        abstract = True


class Sucursal(ConTimestamps):
    nombre = models.CharField(max_length=255, unique=True)
    direccion = models.TextField(null=True, blank=True)
    telefono = models.CharField(max_length=255, null=True, blank=True)
    activa = models.BooleanField(default=True)
    ubicacion = models.ForeignKey(
        "cartera.Ubicacion",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="sucursales",
    )

    class Meta:
        db_table = "sucursales"
        verbose_name_plural = "sucursales"

    def __str__(self):
        return self.nombre


class Usuario(ConTimestamps):
    name = models.CharField(max_length=255)
    email = models.EmailField(max_length=255, unique=True)
    password = models.CharField(max_length=255)
    rol = models.CharField(
        max_length=13,
        choices=RolUsuarioChoices.choices,
        default=RolUsuarioChoices.EMPLEADO,
    )
    remember_token = models.CharField(max_length=100, null=True, blank=True)
    sucursal = models.ForeignKey(
        Sucursal,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="usuarios",
    )

    class Meta:
        db_table = "usuarios"
        constraints = [
            models.CheckConstraint(
                condition=Q(rol__in=RolUsuarioChoices.values),
                name="usuario_rol_valido",
            )
        ]

    def __str__(self):
        return self.email


