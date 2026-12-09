from decimal import Decimal
from types import SimpleNamespace

from django.test import SimpleTestCase

from core.exceptions import ReglaNegocioError
from comprobantes.services.contabilidad import ContabilidadService, LineaAsiento
from inventario.services.inventario import InventarioService


class ReglasContablesTests(SimpleTestCase):
    def test_calcula_iva_it_y_total_segun_formula_de_referencia(self):
        desglose = ContabilidadService.calcular_impuestos_venta(Decimal("97.00"))

        self.assertEqual(desglose.subtotal, Decimal("97.00"))
        self.assertEqual(desglose.iva, Decimal("12.61"))
        self.assertEqual(desglose.it, Decimal("3.39"))
        self.assertEqual(desglose.total, Decimal("113.00"))

    def test_descompone_total_de_referencia(self):
        desglose = ContabilidadService.calcular_desde_total(Decimal("113.00"))

        self.assertEqual(desglose.subtotal, Decimal("97.00"))
        self.assertEqual(desglose.iva, Decimal("12.61"))
        self.assertEqual(desglose.it, Decimal("3.39"))

    def test_asiento_balanceado_acepta_debe_y_haber_iguales(self):
        debe, haber = ContabilidadService.validar_partidas(
            [
                LineaAsiento(1, Decimal("10.00"), Decimal("0.00"), "Débito"),
                LineaAsiento(2, Decimal("0.00"), Decimal("10.00"), "Crédito"),
            ]
        )

        self.assertEqual(debe, Decimal("10.00"))
        self.assertEqual(haber, Decimal("10.00"))

    def test_asiento_no_balanceado_es_rechazado(self):
        with self.assertRaises(ReglaNegocioError):
            ContabilidadService.validar_partidas(
                [
                    LineaAsiento(1, Decimal("10.00"), Decimal("0.00"), "Débito"),
                    LineaAsiento(2, Decimal("0.00"), Decimal("9.00"), "Crédito"),
                ]
            )

    def test_no_permite_montos_negativos_en_partidas(self):
        with self.assertRaises(ReglaNegocioError):
            ContabilidadService.validar_partidas(
                [
                    LineaAsiento(1, Decimal("-1.00"), Decimal("0.00"), "Débito"),
                    LineaAsiento(2, Decimal("0.00"), Decimal("-1.00"), "Crédito"),
                ]
            )


class ReglasInventarioTests(SimpleTestCase):
    def test_consumo_peps_usa_los_lotes_en_el_orden_recibido(self):
        lotes = [
            SimpleNamespace(cantidad_actual=2),
            SimpleNamespace(cantidad_actual=4),
        ]

        asignaciones = InventarioService.calcular_asignaciones_peps(5, lotes)

        self.assertEqual([item.cantidad for item in asignaciones], [2, 3])
        self.assertIs(asignaciones[0].lote, lotes[0])
        self.assertIs(asignaciones[1].lote, lotes[1])

    def test_stock_insuficiente_no_genera_consumos_parciales(self):
        lotes = [SimpleNamespace(cantidad_actual=2)]

        with self.assertRaises(ReglaNegocioError):
            InventarioService.calcular_asignaciones_peps(3, lotes)

    def test_cantidad_fraccionaria_no_es_valida_para_inventario(self):
        with self.assertRaises(ReglaNegocioError):
            InventarioService.calcular_asignaciones_peps(Decimal("1.5"), [])
