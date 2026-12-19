from decimal import Decimal

from django.conf import settings
from django.db import models
from django.db.models import Q

from core.models import ModeloBase

CERO = Decimal("0.00")


class CondicionPagoChoices(models.TextChoices):
    CONTADO = "contado", "Contado"
    CREDITO = "credito", "Crédito"


class MetodoPagoCompraChoices(models.TextChoices):
    EFECTIVO = "efectivo", "Efectivo"
    TRANSFERENCIA = "transferencia", "Transferencia"
    CHEQUE = "cheque", "Cheque"
    OTRO = "otro", "Otro"


class MetodoPagoVentaChoices(models.TextChoices):
    EFECTIVO = "efectivo", "Efectivo"
    TRANSFERENCIA = "transferencia", "Transferencia"
    TARJETA = "tarjeta", "Tarjeta"
    QR = "qr", "QR"
    OTRO = "otro", "Otro"


class EstadoCompraChoices(models.TextChoices):
    PENDIENTE = "pendiente", "Pendiente"
    RECIBIDA = "recibida", "Recibida"
    ANULADA = "anulada", "Anulada"


class EstadoLoteChoices(models.TextChoices):
    ACTIVO = "activo", "Activo"
    AGOTADO = "agotado", "Agotado"
    VENCIDO = "vencido", "Vencido"
    ANULADO = "anulado", "Anulado"


class TipoMovimientoInventarioChoices(models.TextChoices):
    ENTRADA = "entrada", "Entrada"
    SALIDA = "salida", "Salida"
    AJUSTE_ENTRADA = "ajuste_entrada", "Ajuste entrada"
    AJUSTE_SALIDA = "ajuste_salida", "Ajuste salida"
    MERMA = "merma", "Merma"
    ANULACION = "anulacion", "Anulación"


class EstadoVentaChoices(models.TextChoices):
    COMPLETADA = "completada", "Completada"
    ANULADA = "anulada", "Anulada"


class Producto(ModeloBase):
    """Producto comercializable con control de lotes PEPS y enlace contable."""

    codigo = models.CharField(max_length=30, unique=True, db_index=True)
    nombre = models.CharField(max_length=180)
    descripcion = models.TextField(blank=True, default="")
    categoria = models.CharField(max_length=80, blank=True, default="General", db_index=True)
    unidad_medida = models.CharField(max_length=20, default="unidad")
    precio_compra = models.DecimalField(max_digits=14, decimal_places=2, default=CERO)
    precio_venta = models.DecimalField(max_digits=14, decimal_places=2)
    stock_minimo = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("5.00"))
    perecedero = models.BooleanField(default=False)
    activo = models.BooleanField(default=True, db_index=True)

    cuenta_inventario = models.ForeignKey(
        "cuentas.PlanCuenta",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="productos_inventario",
    )
    cuenta_costo_venta = models.ForeignKey(
        "cuentas.PlanCuenta",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="productos_costo_venta",
    )
    cuenta_ingreso = models.ForeignKey(
        "cuentas.PlanCuenta",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="productos_ingreso",
    )

    class Meta:
        db_table = "productos"
        ordering = ["codigo"]
        constraints = [
            models.CheckConstraint(
                condition=Q(precio_compra__gte=CERO),
                name="producto_precio_compra_no_negativo",
            ),
            models.CheckConstraint(
                condition=Q(precio_venta__gt=CERO),
                name="producto_precio_venta_positivo",
            ),
            models.CheckConstraint(
                condition=Q(stock_minimo__gte=CERO),
                name="producto_stock_minimo_no_negativo",
            ),
        ]

    def __str__(self):
        return f"{self.codigo} - {self.nombre}"


class Compra(ModeloBase):
    """Orden de compra a proveedor con recepción a lotes PEPS e integración contable."""

    numero = models.CharField(max_length=30, unique=True, db_index=True)
    correlativo = models.PositiveIntegerField()
    gestion = models.PositiveSmallIntegerField(db_index=True)
    proveedor = models.ForeignKey(
        "cartera.Proveedor",
        on_delete=models.PROTECT,
        related_name="compras",
    )
    fecha = models.DateField(db_index=True)
    fecha_vencimiento = models.DateField(null=True, blank=True)
    numero_factura = models.CharField(max_length=50, blank=True, default="")
    con_factura = models.BooleanField(default=True)
    condicion_pago = models.CharField(
        max_length=15,
        choices=CondicionPagoChoices.choices,
        default=CondicionPagoChoices.CONTADO,
    )
    metodo_pago = models.CharField(
        max_length=20,
        choices=MetodoPagoCompraChoices.choices,
        default=MetodoPagoCompraChoices.EFECTIVO,
    )
    subtotal_neto = models.DecimalField(max_digits=14, decimal_places=2, default=CERO)
    credito_fiscal_iva = models.DecimalField(max_digits=14, decimal_places=2, default=CERO)
    total = models.DecimalField(max_digits=14, decimal_places=2, default=CERO)
    estado = models.CharField(
        max_length=15,
        choices=EstadoCompraChoices.choices,
        default=EstadoCompraChoices.PENDIENTE,
        db_index=True,
    )
    observaciones = models.TextField(blank=True, default="")
    comprobante = models.ForeignKey(
        "comprobantes.Comprobante",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="compras_origen",
    )
    cuenta_cartera = models.ForeignKey(
        "cartera.CuentaCartera",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="compras_origen",
    )
    creado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="compras_creadas",
    )
    recibido_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="compras_recibidas",
    )
    fecha_recepcion = models.DateField(null=True, blank=True)
    anulado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="compras_anuladas",
    )
    motivo_anulacion = models.CharField(max_length=255, blank=True, default="")

    class Meta:
        db_table = "compras"
        ordering = ["-fecha", "-id"]
        constraints = [
            models.UniqueConstraint(
                fields=["gestion", "correlativo"],
                name="compra_secuencia_unica",
            ),
            models.CheckConstraint(
                condition=Q(total__gt=CERO),
                name="compra_total_positivo",
            ),
            models.CheckConstraint(
                condition=Q(subtotal_neto__gte=CERO),
                name="compra_subtotal_no_negativo",
            ),
            models.CheckConstraint(
                condition=Q(credito_fiscal_iva__gte=CERO),
                name="compra_iva_no_negativo",
            ),
        ]

    def __str__(self):
        return f"{self.numero} ({self.get_estado_display()})"


class DetalleCompra(ModeloBase):
    """Línea de detalle de una compra a proveedor."""

    compra = models.ForeignKey(
        Compra,
        on_delete=models.CASCADE,
        related_name="detalles",
    )
    producto = models.ForeignKey(
        Producto,
        on_delete=models.PROTECT,
        related_name="detalles_compra",
    )
    cantidad = models.DecimalField(max_digits=14, decimal_places=2)
    costo_unitario = models.DecimalField(max_digits=14, decimal_places=2)
    costo_neto_unitario = models.DecimalField(max_digits=14, decimal_places=2, default=CERO)
    subtotal = models.DecimalField(max_digits=14, decimal_places=2)
    fecha_caducidad = models.DateField(null=True, blank=True)

    class Meta:
        db_table = "detalle_compras"
        ordering = ["id"]
        constraints = [
            models.CheckConstraint(
                condition=Q(cantidad__gt=CERO),
                name="det_compra_cantidad_positiva",
            ),
            models.CheckConstraint(
                condition=Q(costo_unitario__gt=CERO),
                name="det_compra_costo_positivo",
            ),
            models.CheckConstraint(
                condition=Q(subtotal__gt=CERO),
                name="det_compra_subtotal_positivo",
            ),
        ]

    def __str__(self):
        return f"{self.compra.numero} - {self.producto.codigo} x {self.cantidad}"


class LoteInventario(ModeloBase):
    """Lote de inventario valorado al costo neto sin IVA para despacho PEPS."""

    producto = models.ForeignKey(
        Producto,
        on_delete=models.PROTECT,
        related_name="lotes",
    )
    compra = models.ForeignKey(
        Compra,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="lotes",
    )
    proveedor = models.ForeignKey(
        "cartera.Proveedor",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="lotes_suministrados",
    )
    numero_lote = models.CharField(max_length=40, unique=True, db_index=True)
    cantidad_inicial = models.DecimalField(max_digits=14, decimal_places=2)
    cantidad_actual = models.DecimalField(max_digits=14, decimal_places=2)
    costo_unitario = models.DecimalField(max_digits=14, decimal_places=2)
    fecha_ingreso = models.DateField(db_index=True)
    fecha_caducidad = models.DateField(null=True, blank=True, db_index=True)
    estado = models.CharField(
        max_length=15,
        choices=EstadoLoteChoices.choices,
        default=EstadoLoteChoices.ACTIVO,
        db_index=True,
    )

    class Meta:
        db_table = "lotes_inventario"
        ordering = ["fecha_ingreso", "id"]
        constraints = [
            models.CheckConstraint(
                condition=Q(cantidad_inicial__gt=CERO),
                name="lote_cantidad_inicial_positiva",
            ),
            models.CheckConstraint(
                condition=Q(cantidad_actual__gte=CERO),
                name="lote_cantidad_actual_no_negativa",
            ),
            models.CheckConstraint(
                condition=Q(costo_unitario__gte=CERO),
                name="lote_costo_no_negativo",
            ),
        ]

    def __str__(self):
        return f"{self.numero_lote} ({self.producto.codigo}: {self.cantidad_actual})"


class MovimientoInventario(ModeloBase):
    """Registro inmutable del Kardex de inventario por lote y producto."""

    lote = models.ForeignKey(
        LoteInventario,
        on_delete=models.PROTECT,
        related_name="movimientos",
    )
    producto = models.ForeignKey(
        Producto,
        on_delete=models.PROTECT,
        related_name="movimientos_inventario",
    )
    tipo = models.CharField(
        max_length=20,
        choices=TipoMovimientoInventarioChoices.choices,
        db_index=True,
    )
    cantidad = models.DecimalField(max_digits=14, decimal_places=2)
    saldo_lote = models.DecimalField(max_digits=14, decimal_places=2)
    costo_unitario = models.DecimalField(max_digits=14, decimal_places=2)
    costo_total = models.DecimalField(max_digits=14, decimal_places=2)
    fecha = models.DateField(db_index=True)
    referencia = models.CharField(max_length=80, blank=True, default="")
    observacion = models.CharField(max_length=255, blank=True, default="")
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="movimientos_inventario_registrados",
    )

    class Meta:
        db_table = "movimientos_inventario"
        ordering = ["-fecha", "-id"]
        constraints = [
            models.CheckConstraint(
                condition=Q(cantidad__gt=CERO),
                name="mov_inv_cantidad_positiva",
            ),
            models.CheckConstraint(
                condition=Q(saldo_lote__gte=CERO),
                name="mov_inv_saldo_no_negativo",
            ),
            models.CheckConstraint(
                condition=Q(costo_unitario__gte=CERO),
                name="mov_inv_costo_unitario_no_negativo",
            ),
            models.CheckConstraint(
                condition=Q(costo_total__gte=CERO),
                name="mov_inv_costo_total_no_negativo",
            ),
        ]

    def __str__(self):
        return f"{self.get_tipo_display()} {self.cantidad} - {self.producto.codigo}"


class Venta(ModeloBase):
    """Venta de Punto de Venta (POS) con descuento PEPS y asiento automático."""

    numero = models.CharField(max_length=30, unique=True, db_index=True)
    correlativo = models.PositiveIntegerField()
    gestion = models.PositiveSmallIntegerField(db_index=True)
    cliente = models.ForeignKey(
        "cartera.Cliente",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="ventas",
    )
    fecha = models.DateField(db_index=True)
    fecha_vencimiento = models.DateField(null=True, blank=True)
    con_factura = models.BooleanField(default=True)
    condicion_pago = models.CharField(
        max_length=15,
        choices=CondicionPagoChoices.choices,
        default=CondicionPagoChoices.CONTADO,
    )
    metodo_pago = models.CharField(
        max_length=20,
        choices=MetodoPagoVentaChoices.choices,
        default=MetodoPagoVentaChoices.EFECTIVO,
    )
    subtotal_neto = models.DecimalField(max_digits=14, decimal_places=2, default=CERO)
    debito_fiscal_iva = models.DecimalField(max_digits=14, decimal_places=2, default=CERO)
    impuesto_it = models.DecimalField(max_digits=14, decimal_places=2, default=CERO)
    total = models.DecimalField(max_digits=14, decimal_places=2, default=CERO)
    costo_total_peps = models.DecimalField(max_digits=14, decimal_places=2, default=CERO)
    estado = models.CharField(
        max_length=15,
        choices=EstadoVentaChoices.choices,
        default=EstadoVentaChoices.COMPLETADA,
        db_index=True,
    )
    observaciones = models.TextField(blank=True, default="")
    comprobante = models.ForeignKey(
        "comprobantes.Comprobante",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="ventas_origen",
    )
    cuenta_cartera = models.ForeignKey(
        "cartera.CuentaCartera",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="ventas_origen",
    )
    creado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="ventas_creadas",
    )
    anulado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="ventas_anuladas",
    )
    motivo_anulacion = models.CharField(max_length=255, blank=True, default="")

    class Meta:
        db_table = "ventas"
        ordering = ["-fecha", "-id"]
        constraints = [
            models.UniqueConstraint(
                fields=["gestion", "correlativo"],
                name="venta_secuencia_unica",
            ),
            models.CheckConstraint(
                condition=Q(total__gt=CERO),
                name="venta_total_positivo",
            ),
            models.CheckConstraint(
                condition=Q(subtotal_neto__gte=CERO),
                name="venta_subtotal_no_negativo",
            ),
            models.CheckConstraint(
                condition=Q(debito_fiscal_iva__gte=CERO),
                name="venta_iva_no_negativo",
            ),
            models.CheckConstraint(
                condition=Q(impuesto_it__gte=CERO),
                name="venta_it_no_negativo",
            ),
            models.CheckConstraint(
                condition=Q(costo_total_peps__gte=CERO),
                name="venta_costo_peps_no_negativo",
            ),
        ]

    def __str__(self):
        return f"{self.numero} ({self.get_estado_display()})"


class DetalleVenta(ModeloBase):
    """Línea de venta asociada exactamente al lote PEPS consumido."""

    venta = models.ForeignKey(
        Venta,
        on_delete=models.CASCADE,
        related_name="detalles",
    )
    producto = models.ForeignKey(
        Producto,
        on_delete=models.PROTECT,
        related_name="detalles_venta",
    )
    lote = models.ForeignKey(
        LoteInventario,
        on_delete=models.PROTECT,
        related_name="detalles_venta",
    )
    cantidad = models.DecimalField(max_digits=14, decimal_places=2)
    precio_unitario = models.DecimalField(max_digits=14, decimal_places=2)
    costo_unitario_peps = models.DecimalField(max_digits=14, decimal_places=2)
    subtotal = models.DecimalField(max_digits=14, decimal_places=2)
    costo_total = models.DecimalField(max_digits=14, decimal_places=2)

    class Meta:
        db_table = "detalle_ventas"
        ordering = ["id"]
        constraints = [
            models.CheckConstraint(
                condition=Q(cantidad__gt=CERO),
                name="det_venta_cantidad_positiva",
            ),
            models.CheckConstraint(
                condition=Q(precio_unitario__gt=CERO),
                name="det_venta_precio_positivo",
            ),
            models.CheckConstraint(
                condition=Q(costo_unitario_peps__gte=CERO),
                name="det_venta_costo_peps_no_negativo",
            ),
            models.CheckConstraint(
                condition=Q(subtotal__gt=CERO),
                name="det_venta_subtotal_positivo",
            ),
            models.CheckConstraint(
                condition=Q(costo_total__gte=CERO),
                name="det_venta_costo_total_no_negativo",
            ),
        ]

    def __str__(self):
        return f"{self.venta.numero} - {self.producto.codigo} ({self.lote.numero_lote})"
