import json
import secrets
from datetime import date
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from .models import (
    Cliente,
    CuentaCartera,
    EstadoCarteraChoices,
    MovimientoCartera,
    Proveedor,
    TipoCarteraChoices,
)

Usuario = get_user_model()


class CarteraTests(TestCase):
    def setUp(self):
        self.clave = f"Zentra_{secrets.token_urlsafe(12)}!9"
        self.contador = Usuario.objects.create_user(
            username="cartera_contador",
            password=self.clave,
            rol=Usuario.Rol.CONTADOR,
        )
        self.consulta = Usuario.objects.create_user(
            username="cartera_consulta",
            password=self.clave,
            rol=Usuario.Rol.CONSULTA,
        )
        self.client.force_login(self.contador)

    def _post_json(self, url, payload):
        return self.client.post(
            url,
            data=json.dumps(payload),
            content_type="application/json",
        )

    def test_crud_clientes_y_proveedores_y_toggle_estado(self):
        resp_cli = self._post_json(
            reverse("cartera:cliente_crear"),
            {
                "codigo": "CLI-T01",
                "nombre": "Comercial Los Andes",
                "tipo": "empresa",
                "nit": "123456789",
                "telefono": "70001122",
                "email": "andes@example.com",
                "ciudad": "La Paz",
            },
        )
        self.assertEqual(resp_cli.status_code, 201)
        cli_id = resp_cli.json()["data"]["id"]

        resp_dup = self._post_json(
            reverse("cartera:cliente_crear"),
            {"codigo": "CLI-T01", "nombre": "Duplicado", "tipo": "empresa"},
        )
        self.assertEqual(resp_dup.status_code, 400)
        self.assertIn("codigo", resp_dup.json()["errores"])

        resp_edit = self._post_json(
            reverse("cartera:cliente_editar", args=[cli_id]),
            {
                "codigo": "CLI-T01",
                "nombre": "Comercial Los Andes S.R.L.",
                "tipo": "empresa",
                "ciudad": "Cochabamba",
            },
        )
        self.assertEqual(resp_edit.status_code, 200)
        self.assertEqual(resp_edit.json()["data"]["nombre"], "Comercial Los Andes S.R.L.")

        resp_estado = self._post_json(reverse("cartera:cliente_estado", args=[cli_id]), {})
        self.assertEqual(resp_estado.status_code, 200)
        self.assertFalse(Cliente.objects.get(pk=cli_id).activo)

        resp_prov = self._post_json(
            reverse("cartera:proveedor_crear"),
            {
                "codigo": "PROV-T01",
                "nombre": "Distribuidora Sur",
                "nit": "987654321",
                "ciudad": "Santa Cruz",
            },
        )
        self.assertEqual(resp_prov.status_code, 201)
        prov_id = resp_prov.json()["data"]["id"]
        self.assertTrue(Proveedor.objects.filter(pk=prov_id).exists())

        dt_cli = self.client.get(reverse("cartera:clientes_datatable"), {"draw": 1})
        dt_prov = self.client.get(reverse("cartera:proveedores_datatable"), {"draw": 1})
        self.assertEqual(dt_cli.json()["recordsTotal"], 1)
        self.assertEqual(dt_prov.json()["recordsTotal"], 1)

    def test_cuentas_cartera_cobros_parciales_sobrepago_y_anulacion(self):
        cli = Cliente.objects.create(codigo="CLI-C01", nombre="Cliente Uno", ciudad="La Paz")
        prov = Proveedor.objects.create(codigo="PROV-C01", nombre="Proveedor Uno", ciudad="Oruro")

        resp_cxc = self._post_json(
            reverse("cartera:cuenta_crear"),
            {
                "tipo": TipoCarteraChoices.POR_COBRAR,
                "numero_documento": "CXC-T-001",
                "cliente_id": cli.id,
                "fecha_emision": "2026-12-01",
                "fecha_vencimiento": "2026-12-10",
                "descripcion": "Venta a crédito",
                "monto_total": "1000.00",
            },
        )
        self.assertEqual(resp_cxc.status_code, 201)
        cxc_id = resp_cxc.json()["data"]["id"]

        # Sobrepago rechazado
        resp_sobre = self._post_json(
            reverse("cartera:cuenta_registrar_movimiento", args=[cxc_id]),
            {
                "fecha": "2026-12-05",
                "monto": "1200.00",
                "metodo_pago": "efectivo",
            },
        )
        self.assertEqual(resp_sobre.status_code, 400)
        self.assertIn("monto", resp_sobre.json()["errores"])

        # Cobro parcial -> estado parcial
        resp_parcial = self._post_json(
            reverse("cartera:cuenta_registrar_movimiento", args=[cxc_id]),
            {
                "fecha": "2026-12-05",
                "monto": "400.00",
                "metodo_pago": "transferencia",
                "referencia": "TR-1",
            },
        )
        self.assertEqual(resp_parcial.status_code, 201)
        self.assertEqual(resp_parcial.json()["data"]["estado"], EstadoCarteraChoices.PARCIAL)
        self.assertEqual(resp_parcial.json()["data"]["saldo_pendiente"], "600.00")

        # No permite anular una cuenta con movimientos
        resp_no_anular = self._post_json(reverse("cartera:cuenta_anular", args=[cxc_id]), {})
        self.assertEqual(resp_no_anular.status_code, 400)

        # Cobro restante -> pagada
        resp_total = self._post_json(
            reverse("cartera:cuenta_registrar_movimiento", args=[cxc_id]),
            {
                "fecha": "2026-12-06",
                "monto": "600.00",
                "metodo_pago": "efectivo",
            },
        )
        self.assertEqual(resp_total.status_code, 201)
        self.assertEqual(resp_total.json()["data"]["estado"], EstadoCarteraChoices.PAGADA)
        self.assertEqual(resp_total.json()["data"]["saldo_pendiente"], "0.00")

        # Cuenta por pagar sin movimientos -> se puede anular
        resp_cxp = self._post_json(
            reverse("cartera:cuenta_crear"),
            {
                "tipo": TipoCarteraChoices.POR_PAGAR,
                "numero_documento": "CXP-T-001",
                "proveedor_id": prov.id,
                "fecha_emision": date(2026, 12, 1).isoformat(),
                "fecha_vencimiento": date(2026, 12, 25).isoformat(),
                "descripcion": "Compra crédito",
                "monto_total": "500.00",
            },
        )
        self.assertEqual(resp_cxp.status_code, 201)
        cxp_id = resp_cxp.json()["data"]["id"]

        resp_anular = self._post_json(reverse("cartera:cuenta_anular", args=[cxp_id]), {})
        self.assertEqual(resp_anular.status_code, 200)
        self.assertEqual(
            CuentaCartera.objects.get(pk=cxp_id).estado, EstadoCarteraChoices.ANULADA
        )

        detalle = self.client.get(reverse("cartera:cuenta_detalle", args=[cxc_id]))
        self.assertEqual(detalle.status_code, 200)
        self.assertEqual(len(detalle.json()["data"]["movimientos"]), 2)
        self.assertEqual(MovimientoCartera.objects.filter(cuenta_id=cxc_id).count(), 2)

    def test_permisos_rol_consulta_y_vistas_html(self):
        self.client.force_login(self.consulta)
        self.assertEqual(self.client.get(reverse("cartera:terceros")).status_code, 200)
        self.assertEqual(self.client.get(reverse("cartera:cuentas")).status_code, 200)
        self.assertEqual(
            self._post_json(
                reverse("cartera:cliente_crear"),
                {"codigo": "CLI-X", "nombre": "No permitido", "tipo": "empresa"},
            ).status_code,
            403,
        )
        self.assertEqual(
            self._post_json(
                reverse("cartera:cuenta_crear"),
                {
                    "tipo": "por_cobrar",
                    "numero_documento": "CXC-X",
                    "fecha_emision": "2026-12-01",
                    "fecha_vencimiento": "2026-12-10",
                    "descripcion": "No permitido",
                    "monto_total": "10.00",
                },
            ).status_code,
            403,
        )

    def test_comando_datos_cartera_prueba_es_idempotente(self):
        call_command("cargar_datos_cartera_prueba")
        primero = CuentaCartera.objects.count()
        call_command("cargar_datos_cartera_prueba")
        segundo = CuentaCartera.objects.count()
        self.assertEqual(primero, 6)
        self.assertEqual(segundo, 6)
        self.assertEqual(
            CuentaCartera.objects.filter(numero_documento="CXC-2026-002").get().saldo_pendiente,
            Decimal("3000.00"),
        )
