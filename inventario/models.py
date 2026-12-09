from django.db import models
from django.db.models import Q

from cuentas.models import PlanCuenta
from core.models import ConTimestamps, Sucursal, Usuario


class EstadoLoteChoices(models.TextChoices):
    DISPONIBLE = "disponible", "Disponible"
    NO_DISPONIBLE = "no_disponible", "No disponible"


class TipoMovimientoChoices(models.TextChoices):
    ENTRADA = "entrada", "Entrada"
    SALIDA = "salida", "Salida"
    AJUSTE = "ajuste", "Ajuste"
    MERMA = "merma", "Merma"


class TipoProducto(models.Model):
    nombre = models.CharField(max_length=50, unique=True)

    class Meta:
        db_table = "tipos_producto"

    def __str__(self):
        return self.nombre


class UnidadMedida(models.Model):
    nombre = models.CharField(max_length=50, unique=True)

    class Meta:
        db_table = "unidades_medida"

    def __str__(self):
        return self.nombre


class CategoriaProducto(ConTimestamps):
    nombre = models.CharField(max_length=255, unique=True)
    tipo_producto = models.ForeignKey(TipoProducto, on_delete=models.PROTECT)
    cuenta_inventario = models.ForeignKey(
        PlanCuenta,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="categorias_inventario",
    )
    cuenta_costo_venta = models.ForeignKey(
        PlanCuenta,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="categorias_costo_venta",
    )
    cuenta_ingreso = models.ForeignKey(
        PlanCuenta,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="categorias_ingreso",
    )

    class Meta:
        db_table = "categorias_producto"

    def __str__(self):
        return self.nombre


class Producto(ConTimestamps):
    codigo = models.CharField(max_length=255, unique=True, null=True, blank=True)
    nombre = models.CharField(max_length=255)
    descripcion = models.TextField(null=True, blank=True)
    categoria = models.ForeignKey(CategoriaProducto, on_delete=models.PROTECT)
    unidad_medida = models.ForeignKey(UnidadMedida, on_delete=models.PROTECT)
    stock = models.IntegerField(default=0)
    stock_minimo = models.IntegerField(default=0)
    requiere_lote = models.BooleanField(default=True)
    dias_caducidad = models.IntegerField(null=True, blank=True)
    dias_alerta_vencimiento = models.IntegerField(default=7)
    perecedero = models.BooleanField(default=True)
    activo = models.BooleanField(default=True)

    class Meta:
        db_table = "productos"

    def __str__(self):
        return self.nombre


class LoteInventario(ConTimestamps):
    numero_lote = models.CharField(max_length=255, unique=True)
    fecha_ingreso = models.DateField()
    fecha_caducidad = models.DateField(null=True, blank=True)
    cantidad_inicial = models.IntegerField()
    cantidad_actual = models.IntegerField()
    costo_unitario = models.DecimalField(max_digits=10, decimal_places=2)
    estado = models.CharField(
        max_length=13,
        choices=EstadoLoteChoices.choices,
        default=EstadoLoteChoices.DISPONIBLE,
    )
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE, related_name="lotes")
    sucursal = models.ForeignKey(
        Sucursal,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="lotes_inventario",
    )
    compra = models.ForeignKey(
        "comprobantes.Compra",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="lotes",
    )

    class Meta:
        db_table = "lote_inventarios"
        constraints = [
            models.CheckConstraint(
                condition=Q(estado__in=EstadoLoteChoices.values),
                name="lote_estado_valido",
            )
        ]


class MovimientoInventario(ConTimestamps):
    tipo_movimiento = models.CharField(max_length=7, choices=TipoMovimientoChoices.choices)
    cantidad = models.IntegerField()
    fecha_movimiento = models.DateTimeField()
    costo_unitario = models.DecimalField(max_digits=10, decimal_places=2)
    referencia = models.CharField(max_length=255, null=True, blank=True)
    referencia_id = models.BigIntegerField(null=True, blank=True)
    observaciones = models.TextField(null=True, blank=True)
    lote = models.ForeignKey(LoteInventario, on_delete=models.CASCADE, related_name="movimientos")
    usuario = models.ForeignKey(
        Usuario,
        on_delete=models.CASCADE,
        related_name="movimientos_inventario",
    )

    class Meta:
        db_table = "movimientos_inventario"
        constraints = [
            models.CheckConstraint(
                condition=Q(tipo_movimiento__in=TipoMovimientoChoices.values),
                name="movimiento_tipo_valido",
            )
        ]
