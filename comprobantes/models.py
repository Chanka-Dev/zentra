from django.db import models
from django.db.models import Q

from cartera.models import Cliente, Proveedor
from core.models import ModeloBase, Usuario
from cuentas.models import PlanCuenta


class TipoAsientoChoices(models.TextChoices):
    APERTURA = "apertura", "Apertura"
    CIERRE = "cierre", "Cierre"
    DIARIO = "diario", "Diario"
    AJUSTE = "ajuste", "Ajuste"
    EGRESO = "egreso", "Egreso"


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


class EstadoGastoChoices(models.TextChoices):
    PENDIENTE = "pendiente", "Pendiente"
    PAGADO = "pagado", "Pagado"
    CANCELADO = "cancelado", "Cancelado"


class TipoComprobanteChoices(models.TextChoices):
    FACTURA = "factura", "Factura"
    NOTA_VENTA = "nota_venta", "Nota de venta"


class TipoPagoChoices(models.TextChoices):
    EFECTIVO = "efectivo", "Efectivo"
    TARJETA = "tarjeta", "Tarjeta"
    TRANSFERENCIA = "transferencia", "Transferencia"


class AsientoContable(ModeloBase):
    numero_asiento = models.CharField(max_length=30, unique=True)
    fecha = models.DateField()
    tipo_asiento = models.CharField(
        max_length=10,
        choices=TipoAsientoChoices.choices,
        default=TipoAsientoChoices.DIARIO,
    )
    descripcion = models.CharField(max_length=255)
    origen = models.CharField(max_length=30, null=True, blank=True)
    origen_id = models.PositiveBigIntegerField(null=True, blank=True)
    estado = models.CharField(
        max_length=13,
        choices=EstadoAsientoChoices.choices,
        default=EstadoAsientoChoices.PENDIENTE,
    )
    usuario = models.ForeignKey(
        Usuario,
        on_delete=models.PROTECT,
        related_name="asientos_contables",
    )

    class Meta:
        db_table = "asiento_contables"
        ordering = ("-fecha", "-numero_asiento")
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


class DetalleAsiento(ModeloBase):
    asiento = models.ForeignKey(
        AsientoContable,
        on_delete=models.CASCADE,
        related_name="detalles",
    )
    cuenta = models.ForeignKey(
        PlanCuenta,
        on_delete=models.PROTECT,
        related_name="detalles_asiento",
    )
    debe = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    haber = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    descripcion = models.CharField(max_length=255)

    class Meta:
        db_table = "detalle_asientos"
        constraints = [
            models.CheckConstraint(
                condition=Q(debe__gte=0) & Q(haber__gte=0),
                name="detalle_asiento_importes_no_negativos",
            ),
            models.CheckConstraint(
                condition=Q(debe=0) | Q(haber=0),
                name="detalle_asiento_un_solo_lado",
            ),
        ]


class Compra(ModeloBase):
    numero_compra = models.CharField(max_length=40, unique=True, null=True, blank=True)
    numero_factura = models.CharField(max_length=50, null=True, blank=True)
    proveedor = models.ForeignKey(
        Proveedor,
        on_delete=models.PROTECT,
        related_name="compras",
    )
    usuario = models.ForeignKey(
        Usuario,
        on_delete=models.PROTECT,
        related_name="compras",
    )
    fecha = models.DateField()
    fecha_recepcion = models.DateField(null=True, blank=True)
    subtotal = models.DecimalField(max_digits=14, decimal_places=2)
    impuestos = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    credito_fiscal = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    total = models.DecimalField(max_digits=14, decimal_places=2)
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
    asiento = models.ForeignKey(
        AsientoContable,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="compras",
    )

    class Meta:
        db_table = "compras"
        ordering = ("-fecha", "-pk")
        constraints = [
            models.CheckConstraint(
                condition=Q(estado__in=EstadoCompraChoices.values),
                name="compra_estado_valido",
            ),
            models.CheckConstraint(
                condition=Q(estado_contable__in=EstadoContableChoices.values),
                name="compra_estado_contable_valido",
            ),
            models.CheckConstraint(
                condition=Q(subtotal__gte=0) & Q(impuestos__gte=0) & Q(total__gte=0),
                name="compra_importes_no_negativos",
            ),
        ]


class DetalleCompra(ModeloBase):
    compra = models.ForeignKey(Compra, on_delete=models.CASCADE, related_name="detalles")
    producto = models.ForeignKey(
        "inventario.Producto",
        on_delete=models.PROTECT,
        related_name="detalles_compra",
    )
    lote = models.ForeignKey(
        "inventario.LoteInventario",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="detalles_compra",
    )
    cantidad = models.DecimalField(max_digits=12, decimal_places=3)
    costo_unitario = models.DecimalField(max_digits=14, decimal_places=2)
    subtotal = models.DecimalField(max_digits=14, decimal_places=2)

    class Meta:
        db_table = "detalle_compras"
        constraints = [
            models.CheckConstraint(
                condition=Q(cantidad__gt=0) & Q(costo_unitario__gte=0) & Q(subtotal__gte=0),
                name="detalle_compra_importes_no_negativos",
            )
        ]


class Venta(ModeloBase):
    fecha_hora = models.DateTimeField()
    tipo_comprobante = models.CharField(
        max_length=10,
        choices=TipoComprobanteChoices.choices,
        default=TipoComprobanteChoices.FACTURA,
    )
    numero_comprobante = models.CharField(max_length=50, null=True, blank=True)
    subtotal = models.DecimalField(max_digits=14, decimal_places=2)
    iva = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    it = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    descuento = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    total = models.DecimalField(max_digits=14, decimal_places=2)
    tipo_pago = models.CharField(
        max_length=13,
        choices=TipoPagoChoices.choices,
        default=TipoPagoChoices.EFECTIVO,
    )
    efectivo_recibido = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        null=True,
        blank=True,
    )
    cambio = models.DecimalField(max_digits=14, decimal_places=2, null=True, blank=True)
    observaciones = models.TextField(null=True, blank=True)
    estado_contable = models.CharField(
        max_length=16,
        choices=EstadoContableChoices.choices,
        default=EstadoContableChoices.NO_CONTABILIZADO,
    )
    usuario = models.ForeignKey(Usuario, on_delete=models.PROTECT, related_name="ventas")
    cliente = models.ForeignKey(
        Cliente,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="ventas",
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
        ordering = ("-fecha_hora", "-pk")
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
            models.CheckConstraint(
                condition=Q(subtotal__gte=0)
                & Q(iva__gte=0)
                & Q(it__gte=0)
                & Q(descuento__gte=0)
                & Q(total__gte=0),
                name="venta_importes_no_negativos",
            ),
        ]


class DetalleVenta(ModeloBase):
    venta = models.ForeignKey(Venta, on_delete=models.CASCADE, related_name="detalles")
    producto = models.ForeignKey(
        "inventario.Producto",
        on_delete=models.PROTECT,
        related_name="detalles_venta",
    )
    lote = models.ForeignKey(
        "inventario.LoteInventario",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="detalles_venta",
    )
    cantidad = models.DecimalField(max_digits=12, decimal_places=3)
    precio_unitario = models.DecimalField(max_digits=14, decimal_places=2)
    costo_unitario = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    descuento_unitario = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    subtotal = models.DecimalField(max_digits=14, decimal_places=2)

    class Meta:
        db_table = "detalle_ventas"
        constraints = [
            models.CheckConstraint(
                condition=Q(precio_unitario__gte=0)
                & Q(cantidad__gt=0)
                & Q(costo_unitario__gte=0)
                & Q(descuento_unitario__gte=0)
                & Q(subtotal__gte=0),
                name="detalle_venta_importes_no_negativos",
            ),
            models.CheckConstraint(
                condition=Q(descuento_unitario__lte=models.F("precio_unitario")),
                name="detalle_venta_descuento_limite",
            ),
        ]


class CategoriaGasto(ModeloBase):
    nombre = models.CharField(max_length=255, unique=True)
    cuenta = models.ForeignKey(
        PlanCuenta,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="categorias_gasto",
    )
    activa = models.BooleanField(default=True)

    class Meta:
        db_table = "categoria_gastos"
        ordering = ("nombre",)

    def __str__(self):
        return self.nombre


class GastoOperativo(ModeloBase):
    numero_gasto = models.CharField(max_length=40, unique=True)
    categoria_gasto = models.ForeignKey(
        CategoriaGasto,
        on_delete=models.PROTECT,
        related_name="gastos",
    )
    cuenta = models.ForeignKey(
        PlanCuenta,
        on_delete=models.PROTECT,
        related_name="gastos_operativos",
    )
    descripcion = models.CharField(max_length=500)
    monto = models.DecimalField(max_digits=14, decimal_places=2)
    fecha_gasto = models.DateField()
    proveedor = models.ForeignKey(
        Proveedor,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="gastos",
    )
    tipo_comprobante = models.CharField(max_length=50, null=True, blank=True)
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
    usuario = models.ForeignKey(
        Usuario,
        on_delete=models.PROTECT,
        related_name="gastos_operativos",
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
        ordering = ("-fecha_gasto", "-pk")
        constraints = [
            models.CheckConstraint(
                condition=Q(estado__in=EstadoGastoChoices.values),
                name="gasto_estado_valido",
            ),
            models.CheckConstraint(
                condition=Q(estado_contable__in=EstadoContableChoices.values),
                name="gasto_estado_contable_valido",
            ),
            models.CheckConstraint(
                condition=Q(monto__gt=0),
                name="gasto_monto_positivo",
            ),
        ]
