from django.test import TestCase

from .models import NaturalezaCuentaChoices, PlanCuenta, TipoCuentaChoices


class PlanCuentaSeedTests(TestCase):
    def test_migracion_semilla_carga_cuentas_base_y_jerarquia(self):
        total = PlanCuenta.objects.count()
        self.assertGreater(total, 50)

        caja = PlanCuenta.objects.get(codigo="1.1.1.01")
        self.assertEqual(caja.nombre, "CAJA MONEDA NACIONAL")
        self.assertEqual(caja.tipo_cuenta, TipoCuentaChoices.ACTIVO)
        self.assertEqual(caja.naturaleza, NaturalezaCuentaChoices.DEUDORA)
        self.assertTrue(caja.acepta_movimientos)
        self.assertTrue(caja.activa)
        self.assertIsNotNone(caja.cuenta_padre)
        self.assertEqual(caja.cuenta_padre.codigo, "1.1.1")
        self.assertFalse(caja.cuenta_padre.acepta_movimientos)

    def test_str_y_cuentas_principales_presentes(self):
        ventas = PlanCuenta.objects.get(codigo="5.1.1.01")
        self.assertEqual(str(ventas), "5.1.1.01 - VENTAS")
        self.assertEqual(ventas.tipo_cuenta, TipoCuentaChoices.INGRESO)
        self.assertEqual(ventas.naturaleza, NaturalezaCuentaChoices.ACREEDORA)
