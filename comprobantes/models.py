from decimal import Decimal

from django.conf import settings
from django.db import models
from django.db.models import F, Q

from core.models import ModeloBase


class TipoComprobanteChoices(models.TextChoices):
    INGRESO = "ingreso", "Ingreso"
    EGRESO = "egreso", "Egreso"
    TRASPASO = "traspaso", "Traspaso"
    APERTURA = "apertura", "Apertura"
    AJUSTE = "ajuste", "Ajuste"


class EstadoComprobanteChoices(models.TextChoices):
    BORRADOR = "borrador", "Borrador"
    CONFIRMADO = "confirmado", "Confirmado"
    ANULADO = "anulado", "Anulado"


PREFIJOS_TIPO = {
    TipoComprobanteChoices.INGRESO: "ING",
    TipoComprobanteChoices.EGRESO: "EGR",
    TipoComprobanteChoices.TRASPASO: "TRA",
    TipoComprobanteChoices.APERTURA: "APE",
    TipoComprobanteChoices.AJUSTE: "AJU",
}


class Comprobante(ModeloBase):
    """Comprobante contable de partida doble con validación de cuadre Debe = Haber."""

    numero = models.CharField(max_length=30, unique=True, db_index=True)
    correlativo = models.PositiveIntegerField()
    gestion = models.PositiveSmallIntegerField(db_index=True)
    tipo = models.CharField(
        max_length=15,
        choices=TipoComprobanteChoices.choices,
        default=TipoComprobanteChoices.TRASPASO,
    )
    fecha = models.DateField(db_index=True)
    concepto = models.CharField(max_length=255)
    referencia = models.CharField(max_length=100, blank=True, default="")
    estado = models.CharField(
        max_length=15,
        choices=EstadoComprobanteChoices.choices,
        default=EstadoComprobanteChoices.BORRADOR,
        db_index=True,
    )
    total_debe = models.DecimalField(
        max_digits=14, decimal_places=2, default=Decimal("0.00")
    )
    total_haber = models.DecimalField(
        max_digits=14, decimal_places=2, default=Decimal("0.00")
    )
    creado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="comprobantes_creados",
    )
    confirmado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="comprobantes_confirmados",
    )
    fecha_confirmacion = models.DateTimeField(null=True, blank=True)
    anulado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="comprobantes_anulados",
    )
    fecha_anulacion = models.DateTimeField(null=True, blank=True)
    motivo_anulacion = models.CharField(max_length=255, blank=True, default="")
    cliente = models.ForeignKey(
        "cartera.Cliente",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="comprobantes",
    )
    proveedor = models.ForeignKey(
        "cartera.Proveedor",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="comprobantes",
    )

    class Meta:
        db_table = "comprobantes"
        ordering = ["-fecha", "-id"]
        constraints = [
            models.UniqueConstraint(
                fields=["tipo", "gestion", "correlativo"],
                name="comprobante_secuencia_unica",
            ),
            models.CheckConstraint(
                condition=Q(total_debe__gte=Decimal("0.00")),
                name="comprobante_total_debe_no_negativo",
            ),
            models.CheckConstraint(
                condition=Q(total_haber__gte=Decimal("0.00")),
                name="comprobante_total_haber_no_negativo",
            ),
            models.CheckConstraint(
                condition=Q(cliente__isnull=True) | Q(proveedor__isnull=True),
                name="comprobante_un_solo_tercero",
            ),
            models.CheckConstraint(
                condition=Q(tipo__in=TipoComprobanteChoices.values),
                name="comprobante_tipo_valido",
            ),
            models.CheckConstraint(
                condition=Q(estado__in=EstadoComprobanteChoices.values),
                name="comprobante_estado_valido",
            ),
            models.CheckConstraint(
                condition=~Q(estado=EstadoComprobanteChoices.CONFIRMADO)
                | Q(total_debe=F("total_haber"), total_debe__gt=Decimal("0.00")),
                name="comprobante_confirmado_cuadrado",
            ),
        ]

    @property
    def esta_cuadrado(self):
        return (
            self.total_debe > Decimal("0.00")
            and self.total_debe == self.total_haber
        )

    @property
    def diferencia(self):
        return (self.total_debe - self.total_haber).quantize(Decimal("0.01"))

    def __str__(self):
        return f"{self.numero} ({self.get_estado_display()})"


class ComprobanteLinea(ModeloBase):
    """Línea de detalle contable (Debe o Haber) de un comprobante."""

    comprobante = models.ForeignKey(
        Comprobante,
        on_delete=models.CASCADE,
        related_name="lineas",
    )
    orden = models.PositiveSmallIntegerField(default=1)
    cuenta = models.ForeignKey(
        "cuentas.PlanCuenta",
        on_delete=models.PROTECT,
        related_name="lineas_comprobante",
    )
    descripcion = models.CharField(max_length=255, blank=True, default="")
    debe = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("0.00"))
    haber = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("0.00"))

    class Meta:
        db_table = "comprobante_lineas"
        ordering = ["orden", "id"]
        constraints = [
            models.CheckConstraint(
                condition=Q(debe__gte=Decimal("0.00")),
                name="comprobante_linea_debe_no_negativo",
            ),
            models.CheckConstraint(
                condition=Q(haber__gte=Decimal("0.00")),
                name="comprobante_linea_haber_no_negativo",
            ),
            models.CheckConstraint(
                condition=(
                    Q(debe__gt=Decimal("0.00"), haber=Decimal("0.00"))
                    | Q(haber__gt=Decimal("0.00"), debe=Decimal("0.00"))
                ),
                name="comprobante_linea_un_solo_lado_positivo",
            ),
        ]

    def __str__(self):
        return f"{self.comprobante.numero} #{self.orden} - {self.cuenta.codigo}"
