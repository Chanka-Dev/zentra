from decimal import Decimal

from django.conf import settings
from django.db import models
from django.db.models import Q

from core.models import ModeloBase


class TipoClienteChoices(models.TextChoices):
    PERSONA = "persona", "Persona"
    EMPRESA = "empresa", "Empresa"


class TipoCarteraChoices(models.TextChoices):
    POR_COBRAR = "por_cobrar", "Cuenta por cobrar"
    POR_PAGAR = "por_pagar", "Cuenta por pagar"


class EstadoCarteraChoices(models.TextChoices):
    PENDIENTE = "pendiente", "Pendiente"
    PARCIAL = "parcial", "Pago parcial"
    PAGADA = "pagada", "Pagada"
    ANULADA = "anulada", "Anulada"


class MetodoPagoChoices(models.TextChoices):
    EFECTIVO = "efectivo", "Efectivo"
    TRANSFERENCIA = "transferencia", "Transferencia"
    CHEQUE = "cheque", "Cheque"
    OTRO = "otro", "Otro"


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


class CuentaCartera(ModeloBase):
    """Cuenta por cobrar (cliente) o por pagar (proveedor) con seguimiento de saldo."""

    tipo = models.CharField(max_length=15, choices=TipoCarteraChoices.choices, db_index=True)
    numero_documento = models.CharField(max_length=40, unique=True, db_index=True)
    cliente = models.ForeignKey(
        Cliente,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="cuentas_cartera",
    )
    proveedor = models.ForeignKey(
        Proveedor,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="cuentas_cartera",
    )
    comprobante = models.ForeignKey(
        "comprobantes.Comprobante",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="cuentas_cartera",
    )
    fecha_emision = models.DateField(db_index=True)
    fecha_vencimiento = models.DateField(db_index=True)
    descripcion = models.CharField(max_length=255)
    monto_total = models.DecimalField(max_digits=14, decimal_places=2)
    monto_pagado = models.DecimalField(
        max_digits=14, decimal_places=2, default=Decimal("0.00")
    )
    saldo_pendiente = models.DecimalField(max_digits=14, decimal_places=2)
    estado = models.CharField(
        max_length=15,
        choices=EstadoCarteraChoices.choices,
        default=EstadoCarteraChoices.PENDIENTE,
        db_index=True,
    )
    creado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="cuentas_cartera_creadas",
    )

    class Meta:
        db_table = "cuentas_cartera"
        ordering = ["fecha_vencimiento", "-id"]
        constraints = [
            models.CheckConstraint(
                condition=Q(monto_total__gt=Decimal("0.00")),
                name="cartera_monto_total_positivo",
            ),
            models.CheckConstraint(
                condition=Q(monto_pagado__gte=Decimal("0.00")),
                name="cartera_monto_pagado_no_negativo",
            ),
            models.CheckConstraint(
                condition=Q(saldo_pendiente__gte=Decimal("0.00")),
                name="cartera_saldo_no_negativo",
            ),
            models.CheckConstraint(
                condition=(
                    Q(
                        tipo=TipoCarteraChoices.POR_COBRAR,
                        cliente__isnull=False,
                        proveedor__isnull=True,
                    )
                    | Q(
                        tipo=TipoCarteraChoices.POR_PAGAR,
                        proveedor__isnull=False,
                        cliente__isnull=True,
                    )
                ),
                name="cartera_tipo_tercero_consistente",
            ),
        ]

    def __str__(self):
        return f"{self.numero_documento} ({self.get_tipo_display()})"


class MovimientoCartera(ModeloBase):
    """Cobro o pago parcial/total registrado sobre una cuenta de cartera."""

    cuenta = models.ForeignKey(
        CuentaCartera,
        on_delete=models.CASCADE,
        related_name="movimientos",
    )
    fecha = models.DateField(db_index=True)
    monto = models.DecimalField(max_digits=14, decimal_places=2)
    metodo_pago = models.CharField(
        max_length=20,
        choices=MetodoPagoChoices.choices,
        default=MetodoPagoChoices.EFECTIVO,
    )
    referencia = models.CharField(max_length=80, blank=True, default="")
    observacion = models.CharField(max_length=255, blank=True, default="")
    comprobante = models.ForeignKey(
        "comprobantes.Comprobante",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="movimientos_cartera",
    )
    registrado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="movimientos_cartera_registrados",
    )

    class Meta:
        db_table = "movimientos_cartera"
        ordering = ["-fecha", "-id"]
        constraints = [
            models.CheckConstraint(
                condition=Q(monto__gt=Decimal("0.00")),
                name="mov_cartera_monto_positivo",
            ),
        ]

    def __str__(self):
        return f"{self.cuenta.numero_documento} - Bs {self.monto:.2f}"
