from django.db import models

from cuentas.models import PlanCuenta
from core.models import ConTimestamps


class Libro(ConTimestamps):
    periodo = models.CharField(max_length=255)
    saldo_inicial = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    debe_periodo = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    haber_periodo = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    saldo_final = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    cuenta = models.ForeignKey(PlanCuenta, on_delete=models.CASCADE, related_name="libros")

    class Meta:
        db_table = "libros"
