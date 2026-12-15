from decimal import Decimal
from io import StringIO

from django.contrib.auth import get_user_model
from django.core.management import CommandError, call_command
from django.test import TestCase

from cartera.models import Cliente, Proveedor, TipoClienteChoices
from comprobantes.models import Comprobante, EstadoComprobanteChoices
from cuentas.models import PlanCuenta

Usuario = get_user_model()
REFERENCIA_PRUEBA = "J05-"
REFERENCIAS_CLIENTE = {"J05-009", "J05-011", "J05-021", "J05-023"}
REFERENCIAS_PROVEEDOR = {"J05-005", "J05-014", "J05-024", "J05-025"}


class CargarDatosContablesPruebaTests(TestCase):
    def cargar_caso(self):
        call_command(
            "cargar_datos_contables_prueba",
            stdout=StringIO(),
        )

    def test_carga_caso_j05_balanceado_con_cuentas_y_terceros(self):
        self.cargar_caso()
        self.cargar_caso()

        comprobantes = list(
            Comprobante.objects.filter(referencia__startswith=REFERENCIA_PRUEBA)
            .prefetch_related("lineas__cuenta")
            .order_by("referencia")
        )
        self.assertEqual(len(comprobantes), 25)
        self.assertEqual(
            {comprobante.referencia for comprobante in comprobantes},
            {f"J05-{numero:03d}" for numero in range(1, 26)},
        )
        self.assertEqual(
            sum((comprobante.total_debe for comprobante in comprobantes), Decimal("0.00")),
            Decimal("287520.00"),
        )
        self.assertEqual(
            sum((comprobante.total_haber for comprobante in comprobantes), Decimal("0.00")),
            Decimal("287520.00"),
        )
        self.assertTrue(
            all(
                comprobante.estado == EstadoComprobanteChoices.CONFIRMADO
                and comprobante.total_debe == comprobante.total_haber
                and len(comprobante.lineas.all()) == 2
                for comprobante in comprobantes
            )
        )
        self.assertEqual(
            {
                linea.cuenta.codigo
                for comprobante in comprobantes
                for linea in comprobante.lineas.all()
            },
            {
                "1.1.1.01",
                "1.1.1.04",
                "1.1.2.01",
                "1.1.3.04",
                "1.2.1.03",
                "1.2.1.05",
                "2.1.1",
                "2.1.5.01",
                "3.1",
                "5.1.1.01",
                "6.1",
                "6.4.1.01",
                "6.4.1.04",
                "6.4.1.08",
                "6.4.1.09",
                "6.4.2.02",
            },
        )

        cliente = Cliente.objects.get(codigo="J05-CLI-001")
        proveedor = Proveedor.objects.get(codigo="J05-PROV-001")
        self.assertEqual(cliente.tipo, TipoClienteChoices.EMPRESA)
        self.assertTrue(cliente.activo)
        self.assertTrue(proveedor.activo)
        self.assertEqual(
            set(
                Comprobante.objects.filter(cliente=cliente).values_list(
                    "referencia", flat=True
                )
            ),
            REFERENCIAS_CLIENTE,
        )
        self.assertEqual(
            set(
                Comprobante.objects.filter(proveedor=proveedor).values_list(
                    "referencia", flat=True
                )
            ),
            REFERENCIAS_PROVEEDOR,
        )

        usuario = Usuario.objects.get(username="datos_prueba_f08")
        self.assertFalse(usuario.is_active)
        self.assertFalse(usuario.has_usable_password())

    def test_cuenta_no_disponible_revierte_la_carga_completa(self):
        caja = PlanCuenta.objects.get(codigo="1.1.1.01")
        caja.activa = False
        caja.save(update_fields=["activa", "modificado"])

        with self.assertRaises(CommandError):
            self.cargar_caso()

        self.assertFalse(
            Comprobante.objects.filter(referencia__startswith=REFERENCIA_PRUEBA).exists()
        )
        self.assertFalse(Cliente.objects.filter(codigo="J05-CLI-001").exists())
        self.assertFalse(Proveedor.objects.filter(codigo="J05-PROV-001").exists())
        self.assertFalse(Usuario.objects.filter(username="datos_prueba_f08").exists())
