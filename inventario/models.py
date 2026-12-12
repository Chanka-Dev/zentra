from django.db import models
from django.db.models import Q

from core.models import ModeloBase, Usuario
from cuentas.models import PlanCuenta


class TipoProductoChoices(models.TextChoices):
    VERDURA = "verdura", "Verdura"
    FRUTA = "fruta", "Fruta"
    GRANO = "grano", "Grano"
    LACTEO = "lacteo", "Lácteo"
    OTRO = "otro", "Otro"


class UnidadMedidaChoices(models.TextChoices):
    KILOGRAMO = "kg", "Kilogramo"
    UNIDAD = "unidad", "Unidad"
    LITRO = "litro", "Litro"
    BOLSA = "bolsa", "Bolsa"
    CAJA = "caja", "Caja"


class EstadoLoteChoices(models.TextChoices):
    DISPONIBLE = "disponible", "Disponible"
    NO_DISPONIBLE = "no_disponible", "No disponible"


class TipoMovimientoChoices(models.TextChoices):
    ENTRADA = "entrada", "Entrada"
    SALIDA = "salida", "Salida"
    AJUSTE = "ajuste", "Ajuste"
    MERMA = "merma", "Merma"


class Producto(ModeloBase):
    codigo = models.CharField(max_length=50, unique=True, null=True, blank=True)
    nombre = models.CharField(max_length=255)
    descripcion = models.TextField(null=True, blank=True)
    categoria = models.CharField(max_length=100)
    tipo = models.CharField(max_length=10, choices=TipoProductoChoices.choices)
    unidad_medida = models.CharField(max_length=10, choices=UnidadMedidaChoices.choices)
    precio_compra = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    precio_venta = models.DecimalField(max_digits=14, decimal_places=2)
    stock = models.DecimalField(max_digits=12, decimal_places=3, default=0)
    stock_minimo = models.DecimalField(max_digits=12, decimal_places=3, default=0)
    requiere_lote = models.BooleanField(default=True)
    dias_caducidad = models.PositiveIntegerField(null=True, blank=True)
    dias_alerta_vencimiento = models.PositiveIntegerField(default=7)
    perecedero = models.BooleanField(default=True)
    activo = models.BooleanField(default=True)
    cuenta_inventario = models.ForeignKey(
        PlanCuenta,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="productos_inventario",
    )
    cuenta_costo_venta = models.ForeignKey(
        PlanCuenta,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="productos_costo_venta",
    )
    cuenta_ingreso = models.ForeignKey(
        PlanCuenta,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="productos_ingreso",
    )

    class Meta:
        db_table = "productos"
        ordering = ("nombre",)
        constraints = [
            models.CheckConstraint(
                condition=Q(tipo__in=TipoProductoChoices.values),
                name="producto_tipo_valido",
            ),
            models.CheckConstraint(
                condition=Q(unidad_medida__in=UnidadMedidaChoices.values),
                name="producto_unidad_valida",
            ),
            models.CheckConstraint(
                condition=Q(precio_compra__gte=0) & Q(precio_venta__gte=0),
                name="producto_precios_no_negativos",
            ),
            models.CheckConstraint(
                condition=Q(stock__gte=0) & Q(stock_minimo__gte=0),
                name="producto_stock_no_negativo",
            ),
        ]

    def __str__(self):
        return self.nombre


class LoteInventario(ModeloBase):
    producto = models.ForeignKey(Producto, on_delete=models.PROTECT, related_name="lotes")
    proveedor = models.ForeignKey(
        "cartera.Proveedor",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="lotes",
    )
    compra = models.ForeignKey(
        "comprobantes.Compra",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="lotes",
    )
    numero_lote = models.CharField(max_length=100, unique=True)
    fecha_ingreso = models.DateField()
    fecha_caducidad = models.DateField(null=True, blank=True)
    cantidad_inicial = models.DecimalField(max_digits=12, decimal_places=3)
    cantidad_actual = models.DecimalField(max_digits=12, decimal_places=3)
    costo_unitario = models.DecimalField(max_digits=14, decimal_places=2)
    estado = models.CharField(
        max_length=13,
        choices=EstadoLoteChoices.choices,
        default=EstadoLoteChoices.DISPONIBLE,
    )

    class Meta:
        db_table = "lote_inventarios"
        ordering = ("fecha_ingreso", "fecha_caducidad", "pk")
        constraints = [
            models.CheckConstraint(
                condition=Q(estado__in=EstadoLoteChoices.values),
                name="lote_estado_valido",
            ),
            models.CheckConstraint(
                condition=Q(cantidad_actual__gte=0) & Q(cantidad_inicial__gt=0),
                name="lote_cantidades_validas",
            ),
            models.CheckConstraint(
                condition=Q(costo_unitario__gte=0),
                name="lote_costo_no_negativo",
            ),
        ]

    def __str__(self):
        return self.numero_lote


class MovimientoInventario(ModeloBase):
    lote = models.ForeignKey(
        LoteInventario,
        on_delete=models.PROTECT,
        related_name="movimientos",
    )
    tipo_movimiento = models.CharField(max_length=7, choices=TipoMovimientoChoices.choices)
    cantidad = models.DecimalField(max_digits=12, decimal_places=3)
    fecha_movimiento = models.DateTimeField()
    costo_unitario = models.DecimalField(max_digits=14, decimal_places=2)
    referencia = models.CharField(max_length=100, null=True, blank=True)
    referencia_id = models.PositiveBigIntegerField(null=True, blank=True)
    observaciones = models.TextField(null=True, blank=True)
    usuario = models.ForeignKey(
        Usuario,
        on_delete=models.PROTECT,
        related_name="movimientos_inventario",
    )

    class Meta:
        db_table = "movimientos_inventario"
        ordering = ("fecha_movimiento", "pk")
        constraints = [
            models.CheckConstraint(
                condition=Q(tipo_movimiento__in=TipoMovimientoChoices.values),
                name="movimiento_tipo_valido",
            ),
            models.CheckConstraint(
                condition=~Q(cantidad=0),
                name="movimiento_cantidad_no_cero",
            ),
            models.CheckConstraint(
                condition=Q(costo_unitario__gte=0),
                name="movimiento_costo_no_negativo",
            ),
        ]
