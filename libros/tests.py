import secrets
from datetime import date
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from comprobantes.models import (
    Comprobante,
    ComprobanteLinea,
    EstadoComprobanteChoices,
    TipoComprobanteChoices,
)
from cuentas.models import NaturalezaCuentaChoices, PlanCuenta, TipoCuentaChoices

Usuario = get_user_model()


class LibroDiarioApiTests(TestCase):
    def setUp(self):
        self.usuario = Usuario.objects.create_user(
            username="contador_libro",
            password=secrets.token_urlsafe(16),
            rol=Usuario.Rol.CONTADOR,
        )
        self.cuenta_debe = PlanCuenta.objects.create(
            codigo="8.1.01",
            nombre="Caja libro diario",
            tipo_cuenta=TipoCuentaChoices.ACTIVO,
            subtipo="detalle",
            nivel=3,
            acepta_movimientos=True,
            activa=True,
            naturaleza=NaturalezaCuentaChoices.DEUDORA,
        )
        self.cuenta_haber = PlanCuenta.objects.create(
            codigo="8.4.01",
            nombre="Ingresos libro diario",
            tipo_cuenta=TipoCuentaChoices.INGRESO,
            subtipo="detalle",
            nivel=3,
            acepta_movimientos=True,
            activa=True,
            naturaleza=NaturalezaCuentaChoices.ACREEDORA,
        )
        self.client.force_login(self.usuario)

    def crear_comprobante(self, fecha, estado, numero):
        comprobante = Comprobante.objects.create(
            numero=numero,
            correlativo=int(numero[-5:]),
            gestion=fecha.year,
            tipo=TipoComprobanteChoices.INGRESO,
            fecha=fecha,
            concepto=f"Concepto {numero}",
            estado=estado,
            total_debe=Decimal("125.50"),
            total_haber=Decimal("125.50"),
            creado_por=self.usuario,
            confirmado_por=self.usuario if estado == EstadoComprobanteChoices.CONFIRMADO else None,
        )
        ComprobanteLinea.objects.create(
            comprobante=comprobante,
            orden=1,
            cuenta=self.cuenta_debe,
            descripcion="Entrada de caja",
            debe=Decimal("125.50"),
            haber=Decimal("0.00"),
        )
        ComprobanteLinea.objects.create(
            comprobante=comprobante,
            orden=2,
            cuenta=self.cuenta_haber,
            descripcion="Ingreso",
            debe=Decimal("0.00"),
            haber=Decimal("125.50"),
        )
        return comprobante

    def test_filtra_periodo_y_solo_incluye_comprobantes_confirmados(self):
        incluido = self.crear_comprobante(
            date(2026, 12, 10), EstadoComprobanteChoices.CONFIRMADO, "ING-2026-00001"
        )
        self.crear_comprobante(
            date(2026, 12, 10), EstadoComprobanteChoices.BORRADOR, "ING-2026-00002"
        )
        self.crear_comprobante(
            date(2026, 12, 10), EstadoComprobanteChoices.ANULADO, "ING-2026-00003"
        )
        self.crear_comprobante(
            date(2027, 1, 1), EstadoComprobanteChoices.CONFIRMADO, "ING-2027-00001"
        )

        respuesta = self.client.get(
            reverse("libros:diario_json"),
            {"fecha_desde": "2026-12-10", "fecha_hasta": "2026-12-10"},
        )

        self.assertEqual(respuesta.status_code, 200)
        cuerpo = respuesta.json()
        self.assertEqual([fila["id"] for fila in cuerpo["data"]], [incluido.id])
        self.assertEqual(cuerpo["data"][0]["lineas"][0]["cuenta_codigo"], "8.1.01")
        self.assertEqual(cuerpo["totales"]["comprobantes"], 1)
        self.assertEqual(cuerpo["totales"]["total_debe"], "125.50")
        self.assertEqual(cuerpo["totales"]["total_haber"], "125.50")

    def test_rechaza_periodo_invalido(self):
        respuesta = self.client.get(
            reverse("libros:diario_json"),
            {"fecha_desde": "2026-12-31", "fecha_hasta": "2026-12-01"},
        )

        self.assertEqual(respuesta.status_code, 400)
        self.assertIn("periodo", respuesta.json()["errores"])

    def test_periodo_sin_movimientos_devuelve_totales_en_cero(self):
        respuesta = self.client.get(
            reverse("libros:diario_json"),
            {"fecha_desde": "2026-12-01", "fecha_hasta": "2026-12-31"},
        )

        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.json()["data"], [])
        self.assertEqual(
            respuesta.json()["totales"],
            {"comprobantes": 0, "total_debe": "0.00", "total_haber": "0.00"},
        )

    def test_rechaza_fecha_con_formato_invalido(self):
        respuesta = self.client.get(
            reverse("libros:diario_json"),
            {"fecha_desde": "10-12-2026", "fecha_hasta": "2026-12-31"},
        )

        self.assertEqual(respuesta.status_code, 400)
        self.assertIn("fecha_desde", respuesta.json()["errores"])

    def test_endpoint_requiere_autenticacion(self):
        self.client.logout()

        respuesta = self.client.get(reverse("libros:diario_json"))

        self.assertEqual(respuesta.status_code, 401)
