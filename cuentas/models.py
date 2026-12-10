from django.db import models
from django.db.models import Q

from core.models import ModeloBase


class TipoCuentaChoices(models.TextChoices):
    ACTIVO = "activo", "Activo"
    PASIVO = "pasivo", "Pasivo"
    PATRIMONIO = "patrimonio", "Patrimonio"
    INGRESO = "ingreso", "Ingreso"
    GASTO = "gasto", "Gasto"


class NaturalezaCuentaChoices(models.TextChoices):
    DEUDORA = "deudora", "Deudora"
    ACREEDORA = "acreedora", "Acreedora"


class PlanCuenta(ModeloBase):
    """Catálogo jerárquico de cuentas contables del sistema."""

    codigo = models.CharField(max_length=255, unique=True)
    nombre = models.CharField(max_length=255)
    tipo_cuenta = models.CharField(max_length=10, choices=TipoCuentaChoices.choices)
    subtipo = models.CharField(max_length=255)
    nivel = models.IntegerField()
    acepta_movimientos = models.BooleanField(default=True)
    activa = models.BooleanField(default=True)
    naturaleza = models.CharField(max_length=10, choices=NaturalezaCuentaChoices.choices)
    cuenta_padre = models.ForeignKey(
        "self",
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        related_name="subcuentas",
    )

    class Meta:
        db_table = "plan_cuentas"
        ordering = ["codigo"]
        constraints = [
            models.CheckConstraint(
                condition=Q(tipo_cuenta__in=TipoCuentaChoices.values),
                name="plan_cuenta_tipo_valido",
            ),
            models.CheckConstraint(
                condition=Q(naturaleza__in=NaturalezaCuentaChoices.values),
                name="plan_cuenta_naturaleza_valida",
            ),
        ]

    def __str__(self):
        return f"{self.codigo} - {self.nombre}"
