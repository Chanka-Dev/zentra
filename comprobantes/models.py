from django.db import models
from django.db.models import Q

from cartera.models import Persona
from cuentas.models import PlanCuenta
from core.models import ConTimestamps, Sucursal, Usuario
from inventario.models import LoteInventario, Producto


class TipoAsientoChoices(models.TextChoices):
    APERTURA = "apertura", "Apertura"
    CIERRE = "cierre", "Cierre"
    DIARIO = "diario", "Diario"
    AJUSTE = "ajuste", "Ajuste"


class EstadoAsientoChoices(models.TextChoices):
    PENDIENTE = "pendiente", "Pendiente"
    CONTABILIZADO = "contabilizado", "Contabilizado"
    ANULADO = "anulado", "Anulado"


class EstadoCompraChoices(models.TextChoices):
    PENDIENTE = "pendiente", "Pendiente"
    RECIBIDA = "recibida", "Recibida"
    CANCELADA = "cancelada", "Cancelada"


class EstadoContableChoices(models.TextChoices):
    NO_CONTABILIZADO = "no_contabilizado", "No contabilizado"
    CONTABILIZADO = "contabilizado", "Contabilizado"
    ANULADO = "anulado", "Anulado"


class TipoComprobanteChoices(models.TextChoices):
    FACTURA = "factura", "Factura"
    NOTA_VENTA = "nota_venta", "Nota de venta"


class TipoPagoChoices(models.TextChoices):
    EFECTIVO = "efectivo", "Efectivo"
    TARJETA = "tarjeta", "Tarjeta"
    TRANSFERENCIA = "transferencia", "Transferencia"


class EstadoGastoChoices(models.TextChoices):
    PENDIENTE = "pendiente", "Pendiente"
    PAGADO = "pagado", "Pagado"
    CANCELADO = "cancelado", "Cancelado"


class AsientoContable(ConTimestamps):
    numero_asiento = models.CharField(max_length=255, unique=True)
    fecha = models.DateField()
    tipo_asiento = models.CharField(
        max_length=8,
        choices=TipoAsientoChoices.choices,
        default=TipoAsientoChoices.DIARIO,
    )
    descripcion = models.CharField(max_length=255)
    estado = models.CharField(
        max_length=13,
        choices=EstadoAsientoChoices.choices,
        default=EstadoAsientoChoices.PENDIENTE,
    )
    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE)
    sucursal = models.ForeignKey(
        Sucursal,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="asientos",
    )

    class Meta:
        db_table = "asiento_contables"
        constraints = [
            models.CheckConstraint(
                condition=Q(tipo_asiento__in=TipoAsientoChoices.values),
                name="asiento_tipo_valido",
            ),
            models.CheckConstraint(
                condition=Q(estado__in=EstadoAsientoChoices.values),
                name="asiento_estado_valido",
            ),
        ]

    def __str__(self):
        return self.numero_asiento


class DetalleAsiento(ConTimestamps):
    debe = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    haber = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    descripcion = models.CharField(max_length=255)
    asiento = models.ForeignKey(AsientoContable, on_delete=models.CASCADE, related_name="detalles")
    cuenta = models.ForeignKey(PlanCuenta, on_delete=models.CASCADE, related_name="detalles_asiento")

    class Meta:
        db_table = "detalle_asientos"


class Compra(ConTimestamps):
    numero_compra = models.CharField(max_length=255, unique=True, null=True, blank=True)
    numero_factura = models.CharField(max_length=255, null=True, blank=True)
    fecha_compra = models.DateField()
    fecha_recepcion = models.DateField(null=True, blank=True)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)
    impuestos = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    observaciones = models.TextField(null=True, blank=True)
    estado = models.CharField(
        max_length=10,
        choices=EstadoCompraChoices.choices,
        default=EstadoCompraChoices.PENDIENTE,
    )
    estado_contable = models.CharField(
        max_length=16,
        choices=EstadoContableChoices.choices,
        default=EstadoContableChoices.NO_CONTABILIZADO,
    )
    proveedor = models.ForeignKey(Persona, on_delete=models.CASCADE, related_name="compras_como_proveedor")
    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name="compras")
    sucursal = models.ForeignKey(
        Sucursal,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="compras",
    )
    asiento = models.ForeignKey(
        AsientoContable,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="compras",
    )

    class Meta:
        db_table = "compras"
        constraints = [
            models.CheckConstraint(condition=Q(estado__in=EstadoCompraChoices.values), name="compra_estado_valido"),
            models.CheckConstraint(
                condition=Q(estado_contable__in=EstadoContableChoices.values),
                name="compra_estado_contable_valido",
            ),
        ]


class DetalleCompra(ConTimestamps):
    cantidad = models.IntegerField()
    costo_unitario = models.DecimalField(max_digits=10, decimal_places=2)
    compra = models.ForeignKey(Compra, on_delete=models.CASCADE, related_name="detalles")
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE, related_name="detalles_compra")
    lote = models.ForeignKey(
        LoteInventario,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="detalles_compra",
    )

    class Meta:
        db_table = "detalle_compras"


class Venta(ConTimestamps):
    fecha_hora = models.DateTimeField()
    tipo_comprobante = models.CharField(
        max_length=10,
        choices=TipoComprobanteChoices.choices,
        default=TipoComprobanteChoices.FACTURA,
    )
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)
    iva = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    it = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    descuento = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    tipo_pago = models.CharField(
        max_length=13,
        choices=TipoPagoChoices.choices,
        default=TipoPagoChoices.EFECTIVO,
    )
    efectivo_recibido = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    observaciones = models.TextField(null=True, blank=True)
    estado_contable = models.CharField(
        max_length=16,
        choices=EstadoContableChoices.choices,
        default=EstadoContableChoices.NO_CONTABILIZADO,
    )
    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name="ventas")
    sucursal = models.ForeignKey(
        Sucursal,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="ventas",
    )
    cliente = models.ForeignKey(
        Persona,
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        related_name="ventas_como_cliente",
    )
    asiento = models.ForeignKey(
        AsientoContable,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="ventas",
    )

    class Meta:
        db_table = "ventas"
        constraints = [
            models.CheckConstraint(
                condition=Q(tipo_comprobante__in=TipoComprobanteChoices.values),
                name="venta_tipo_comprobante_valido",
            ),
            models.CheckConstraint(
                condition=Q(tipo_pago__in=TipoPagoChoices.values),
                name="venta_tipo_pago_valido",
            ),
            models.CheckConstraint(
                condition=Q(estado_contable__in=EstadoContableChoices.values),
                name="venta_estado_contable_valido",
            ),
        ]


class DetalleVenta(ConTimestamps):
    cantidad = models.IntegerField()
    precio_unitario = models.DecimalField(max_digits=10, decimal_places=2)
    costo_unitario = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    descuento_unitario = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    venta = models.ForeignKey(Venta, on_delete=models.CASCADE, related_name="detalles")
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE, related_name="detalles_venta")
    lote = models.ForeignKey(
        LoteInventario,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="detalles_venta",
    )

    class Meta:
        db_table = "detalle_ventas"


class CategoriaGasto(ConTimestamps):
    nombre = models.CharField(max_length=255, unique=True)
    activa = models.BooleanField(default=True)
    cuenta = models.ForeignKey(
        PlanCuenta,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="categorias_gasto",
    )

    class Meta:
        db_table = "categoria_gastos"

    def __str__(self):
        return self.nombre


class GastoOperativo(ConTimestamps):
    numero_gasto = models.CharField(max_length=255, unique=True)
    descripcion = models.CharField(max_length=255)
    fecha_gasto = models.DateField()
    monto = models.DecimalField(max_digits=10, decimal_places=2)
    tipo_comprobante = models.CharField(max_length=255, null=True, blank=True)
    estado = models.CharField(
        max_length=10,
        choices=EstadoGastoChoices.choices,
        default=EstadoGastoChoices.PENDIENTE,
    )
    estado_contable = models.CharField(
        max_length=16,
        choices=EstadoContableChoices.choices,
        default=EstadoContableChoices.NO_CONTABILIZADO,
    )
    categoria_gasto = models.ForeignKey(CategoriaGasto, on_delete=models.CASCADE, related_name="gastos")
    proveedor = models.ForeignKey(
        Persona,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="gastos_como_proveedor",
    )
    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name="gastos")
    sucursal = models.ForeignKey(
        Sucursal,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="gastos",
    )
    asiento = models.ForeignKey(
        AsientoContable,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="gastos",
    )

    class Meta:
        db_table = "gasto_operativos"
        constraints = [
            models.CheckConstraint(condition=Q(estado__in=EstadoGastoChoices.values), name="gasto_estado_valido"),
            models.CheckConstraint(
                condition=Q(estado_contable__in=EstadoContableChoices.values),
                name="gasto_estado_contable_valido",
            ),
        ]
