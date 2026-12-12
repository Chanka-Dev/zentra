from datetime import date
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase

from cartera.models import Proveedor
from core.exceptions import ReglaNegocioError
from cuentas.models import PlanCuenta
from inventario.models import Producto, TipoProductoChoices, UnidadMedidaChoices
from inventario.services.inventario import InventarioService

from .models import EstadoAsientoChoices, EstadoContableChoices, Venta
from .services.contabilidad import ContabilidadService
from .services.operaciones import ComprasService, VentasService

Usuario = get_user_model()


class OperacionesContablesTests(TestCase):
    def setUp(self):
        self.usuario = Usuario.objects.create_user(
            username="contador",
            password="prueba-segura-123",
            rol=Usuario.Rol.CONTADOR,
        )
        self.proveedor = Proveedor.objects.create(nombre="Proveedor de prueba")
        self.producto = Producto.objects.create(
            nombre="Producto de prueba",
            categoria="General",
            tipo=TipoProductoChoices.OTRO,
            unidad_medida=UnidadMedidaChoices.UNIDAD,
            precio_compra=Decimal("5.00"),
            precio_venta=Decimal("100.00"),
            stock_minimo=Decimal("0.000"),
            perecedero=False,
        )

    def test_venta_usa_peps_y_se_anula_reponiendo_existencias(self):
        lote = InventarioService().registrar_entrada(
            producto_id=self.producto.pk,
            cantidad=Decimal("3.000"),
            costo_unitario=Decimal("5.00"),
            usuario=self.usuario,
        )

        venta = VentasService().registrar_venta(
            items=[
                {
                    "producto_id": self.producto.pk,
                    "cantidad": "2",
                    "precio_unitario": "100.00",
                }
            ],
            usuario=self.usuario,
            efectivo_recibido="250.00",
        )

        venta.refresh_from_db()
        lote.refresh_from_db()
        self.assertEqual(venta.estado_contable, EstadoContableChoices.CONTABILIZADO)
        self.assertEqual(venta.detalles.get().lote_id, lote.pk)
        self.assertEqual(lote.cantidad_actual, Decimal("1.000"))
        debe, haber = ContabilidadService.validar_partidas(
            [
                {
                    "debe": linea.debe,
                    "haber": linea.haber,
                    "descripcion": linea.descripcion,
                }
                for linea in venta.asiento.detalles.all()
            ]
        )
        self.assertEqual(debe, Decimal("242.99"))
        self.assertEqual(haber, Decimal("242.99"))

        VentasService().anular_venta(venta.pk, self.usuario)
        venta.refresh_from_db()
        lote.refresh_from_db()
        venta.asiento.refresh_from_db()
        self.assertEqual(venta.estado_contable, EstadoContableChoices.ANULADO)
        self.assertEqual(venta.asiento.estado, EstadoAsientoChoices.ANULADO)
        self.assertEqual(lote.cantidad_actual, Decimal("3.000"))

    def test_falla_una_venta_sin_stock_sin_guardar_operacion_parcial(self):
        with self.assertRaisesRegex(ReglaNegocioError, "Stock insuficiente"):
            VentasService().registrar_venta(
                items=[
                    {
                        "producto_id": self.producto.pk,
                        "cantidad": "1",
                        "precio_unitario": "100.00",
                    }
                ],
                usuario=self.usuario,
                efectivo_recibido="200.00",
            )

        self.assertFalse(Venta.objects.exists())

    def test_compra_recibida_crea_lote_y_asiento_balanceado(self):
        compra = ComprasService().crear_compra(
            proveedor_id=self.proveedor.pk,
            fecha="2026-12-10",
            usuario=self.usuario,
            detalles=[
                {
                    "producto_id": self.producto.pk,
                    "cantidad": "2",
                    "costo_unitario": "5.00",
                }
            ],
            impuestos="1.00",
        )

        ComprasService().recibir_compra(
            compra_id=compra.pk,
            usuario=self.usuario,
            fecha_recepcion="2026-12-10",
        )
        compra.refresh_from_db()
        detalle = compra.detalles.get()
        self.assertEqual(compra.estado, "recibida")
        self.assertEqual(compra.estado_contable, EstadoContableChoices.CONTABILIZADO)
        self.assertIsNotNone(detalle.lote_id)
        debe, haber = ContabilidadService.validar_partidas(
            [
                {
                    "debe": linea.debe,
                    "haber": linea.haber,
                    "descripcion": linea.descripcion,
                }
                for linea in compra.asiento.detalles.all()
            ]
        )
        self.assertEqual(debe, haber)

    def test_asiento_pendiente_rechaza_contabilizacion_desbalanceada(self):
        cuenta_caja = PlanCuenta.objects.get(codigo="1.1.1.01")
        cuenta_ventas = PlanCuenta.objects.get(codigo="5.1.1.01")
        asiento = ContabilidadService().crear_asiento(
            fecha=date(2026, 12, 10),
            descripcion="Asiento pendiente",
            usuario=self.usuario,
            contabilizado=False,
            lineas=[
                {
                    "cuenta_id": cuenta_caja.pk,
                    "debe": "10.00",
                    "haber": "0.00",
                    "descripcion": "Debe",
                },
                {
                    "cuenta_id": cuenta_ventas.pk,
                    "debe": "0.00",
                    "haber": "9.00",
                    "descripcion": "Haber",
                },
            ],
        )

        with self.assertRaisesRegex(ReglaNegocioError, "no está balanceado"):
            ContabilidadService().contabilizar_asiento(asiento.pk)

        asiento.refresh_from_db()
        self.assertEqual(asiento.estado, EstadoAsientoChoices.PENDIENTE)
