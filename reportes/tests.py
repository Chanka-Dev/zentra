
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


class ReportesApiTests(TestCase):
    def setUp(self):
        self.usuario = Usuario.objects.create_user(
            username="contador_reportes",
            password=secrets.token_urlsafe(16),
            rol=Usuario.Rol.CONTADOR,
        )
        self.caja = self.crear_cuenta(
            "9.1.01", "Caja reportes", TipoCuentaChoices.ACTIVO, NaturalezaCuentaChoices.DEUDORA
        )
        self.pasivo = self.crear_cuenta(
            "9.2.01", "Pasivo reportes", TipoCuentaChoices.PASIVO, NaturalezaCuentaChoices.ACREEDORA
        )
        self.patrimonio = self.crear_cuenta(
            "9.3.01", "Capital reportes", TipoCuentaChoices.PATRIMONIO,
            NaturalezaCuentaChoices.ACREEDORA
        )
        self.ingreso = self.crear_cuenta(
            "9.5.01", "Ingreso reportes", TipoCuentaChoices.INGRESO,
            NaturalezaCuentaChoices.ACREEDORA
        )
        self.gasto = self.crear_cuenta(
            "9.6.01", "Gasto reportes", TipoCuentaChoices.GASTO, NaturalezaCuentaChoices.DEUDORA
        )
        self.client.force_login(self.usuario)

    def crear_cuenta(self, codigo, nombre, tipo, naturaleza):
        return PlanCuenta.objects.create(
            codigo=codigo,
            nombre=nombre,
            tipo_cuenta=tipo,
            subtipo="detalle",
            nivel=3,
            acepta_movimientos=True,
            activa=True,
            naturaleza=naturaleza,
        )

    def crear_movimiento(self, numero, fecha, cuenta, debe, haber, estado=None):
        importe = max(debe, haber)
        estado = estado or EstadoComprobanteChoices.CONFIRMADO
        comprobante = Comprobante.objects.create(
            numero=numero,
            correlativo=int(numero[-5:]),
            gestion=fecha.year,
            tipo=TipoComprobanteChoices.AJUSTE,
            fecha=fecha,
            concepto=f"Movimiento {numero}",
            estado=estado,
            total_debe=importe,
            total_haber=importe,
            creado_por=self.usuario,
            confirmado_por=self.usuario if estado == EstadoComprobanteChoices.CONFIRMADO else None,
        )
        contrapartida = self.caja if cuenta != self.caja else self.patrimonio
        ComprobanteLinea.objects.create(
            comprobante=comprobante,
            orden=1,
            cuenta=cuenta,
            debe=debe,
            haber=haber,
        )
        ComprobanteLinea.objects.create(
            comprobante=comprobante,
            orden=2,
            cuenta=contrapartida,
            debe=haber,
            haber=debe,
        )
        return comprobante

    def test_balance_general_calcula_saldos_y_ecuacion_contable(self):
        self.crear_movimiento(
            "AJU-2026-00001", date(2026, 1, 1), self.caja, Decimal("100.00"), Decimal("0.00")
        )
        self.crear_movimiento(
            "AJU-2026-00002", date(2026, 12, 10), self.ingreso,
            Decimal("0.00"), Decimal("60.00")
        )
        self.crear_movimiento(
            "AJU-2026-00003", date(2026, 12, 11), self.gasto,
            Decimal("20.00"), Decimal("0.00")
        )
        self.crear_movimiento(
            "AJU-2026-00004", date(2026, 12, 12), self.pasivo,
            Decimal("0.00"), Decimal("25.00")
        )
        self.crear_movimiento(
            "AJU-2026-00005", date(2027, 1, 1), self.ingreso,
            Decimal("0.00"), Decimal("100.00")
        )

        respuesta = self.client.get(
            reverse("reportes:balance_general_json"), {"fecha": "2026-12-31"}
        )

        self.assertEqual(respuesta.status_code, 200)
        cuerpo = respuesta.json()
        self.assertEqual(cuerpo["activo"]["total"], "165.00")
        self.assertEqual(cuerpo["pasivo"]["total"], "25.00")
        self.assertEqual(cuerpo["patrimonio"]["total"], "100.00")
        self.assertEqual(cuerpo["resultado_ejercicio"], "40.00")
        self.assertEqual(cuerpo["total_pasivo_mas_patrimonio_y_resultado"], "165.00")
        self.assertTrue(cuerpo["balance_verificacion"])

    def test_estado_resultados_filtra_periodo_y_excluye_no_confirmados(self):
        self.crear_movimiento(
            "AJU-2026-00001", date(2026, 12, 10), self.ingreso,
            Decimal("0.00"), Decimal("60.00")
        )
        self.crear_movimiento(
            "AJU-2026-00002", date(2026, 12, 11), self.gasto,
            Decimal("20.00"), Decimal("0.00")
        )
        self.crear_movimiento(
            "AJU-2026-00003", date(2026, 11, 30), self.ingreso,
            Decimal("0.00"), Decimal("100.00")
        )
        self.crear_movimiento(
            "AJU-2026-00004", date(2026, 12, 12), self.ingreso,
            Decimal("0.00"), Decimal("50.00"), EstadoComprobanteChoices.BORRADOR
        )

        respuesta = self.client.get(
            reverse("reportes:estado_resultados_json"),
            {"fecha_desde": "2026-12-01", "fecha_hasta": "2026-12-31"},
        )

        self.assertEqual(respuesta.status_code, 200)
        cuerpo = respuesta.json()
        self.assertEqual(cuerpo["ingresos"]["total"], "60.00")
        self.assertEqual(cuerpo["gastos"]["total"], "20.00")
        self.assertEqual(cuerpo["utilidad_antes_impuestos"], "40.00")
        self.assertEqual(cuerpo["iue"], "10.00")
        self.assertEqual(cuerpo["utilidad_neta"], "30.00")

    def test_rechaza_periodos_invalidos(self):
        for parametros, campo_error in (
            ({"fecha": "31-12-2026"}, "fecha"),
            ({"fecha_desde": "2026-12-31", "fecha_hasta": "2026-12-01"}, "periodo"),
        ):
            with self.subTest(parametros=parametros):
                respuesta = self.client.get(
                    reverse("reportes:estado_resultados_json")
                    if "fecha_desde" in parametros
                    else reverse("reportes:balance_general_json"),
                    parametros,
                )
                self.assertEqual(respuesta.status_code, 400)
                self.assertIn(campo_error, respuesta.json()["errores"])

    def test_endpoint_requiere_autenticacion(self):
        self.client.logout()

        for nombre in (
            "reportes:balance_general_json",
            "reportes:comprobantes_json",
            "reportes:movimientos_cuenta_json",
            "reportes:resumen_ingresos_gastos_json",
        ):
            with self.subTest(endpoint=nombre):
                respuesta = self.client.get(reverse(nombre))
                self.assertEqual(respuesta.status_code, 401)

    def test_reporte_comprobantes_filtra_por_periodo_tipo_estado_y_busqueda(self):
        self.crear_movimiento(
            "AJU-2026-00001", date(2026, 12, 5), self.caja, Decimal("100.00"), Decimal("0.00")
        )
        c2 = self.crear_movimiento(
            "AJU-2026-00002",
            date(2026, 12, 8),
            self.gasto,
            Decimal("30.00"),
            Decimal("0.00"),
            EstadoComprobanteChoices.BORRADOR,
        )
        c2.tipo = TipoComprobanteChoices.EGRESO
        c2.concepto = "Pago papelería diciembre"
        c2.save(update_fields=["tipo", "concepto"])
        self.crear_movimiento(
            "AJU-2026-00003", date(2026, 11, 28), self.ingreso, Decimal("0.00"), Decimal("40.00")
        )

        resp = self.client.get(
            reverse("reportes:comprobantes_json"),
            {"fecha_desde": "2026-12-01", "fecha_hasta": "2026-12-31"},
        )
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertTrue(data["ok"])
        self.assertEqual(data["totales"]["comprobantes"], 2)
        self.assertEqual(data["totales"]["confirmados"], 1)
        self.assertEqual(data["totales"]["borradores"], 1)
        self.assertEqual(data["totales"]["total_debe"], "130.00")

        resp_filtro = self.client.get(
            reverse("reportes:comprobantes_json"),
            {
                "fecha_desde": "2026-12-01",
                "fecha_hasta": "2026-12-31",
                "tipo": "egreso",
                "estado": "borrador",
                "q": "papelería",
            },
        )
        self.assertEqual(resp_filtro.status_code, 200)
        self.assertEqual(resp_filtro.json()["totales"]["comprobantes"], 1)
        self.assertEqual(resp_filtro.json()["data"][0]["numero"], "AJU-2026-00002")

        resp_invalido = self.client.get(
            reverse("reportes:comprobantes_json"),
            {"tipo": "inexistente", "estado": "otro"},
        )
        self.assertEqual(resp_invalido.status_code, 400)
        self.assertIn("tipo", resp_invalido.json()["errores"])
        self.assertIn("estado", resp_invalido.json()["errores"])

    def test_movimientos_por_cuenta_resumen_y_detalle_con_saldo_acumulado(self):
        self.crear_movimiento(
            "AJU-2026-00001", date(2026, 11, 20), self.caja, Decimal("100.00"), Decimal("0.00")
        )
        self.crear_movimiento(
            "AJU-2026-00002", date(2026, 12, 4), self.caja, Decimal("50.00"), Decimal("0.00")
        )
        self.crear_movimiento(
            "AJU-2026-00003", date(2026, 12, 9), self.caja, Decimal("0.00"), Decimal("30.00")
        )
        self.crear_movimiento(
            "AJU-2026-00004",
            date(2026, 12, 10),
            self.caja,
            Decimal("200.00"),
            Decimal("0.00"),
            EstadoComprobanteChoices.BORRADOR,
        )

        resp_resumen = self.client.get(
            reverse("reportes:movimientos_cuenta_json"),
            {"fecha_desde": "2026-12-01", "fecha_hasta": "2026-12-31"},
        )
        self.assertEqual(resp_resumen.status_code, 200)
        resumen = resp_resumen.json()
        self.assertEqual(resumen["modo"], "resumen")
        self.assertEqual(resumen["totales"]["cuentas"], 2)
        fila_caja = next(f for f in resumen["data"] if f["cuenta_id"] == self.caja.id)
        self.assertEqual(fila_caja["total_debe"], "50.00")
        self.assertEqual(fila_caja["total_haber"], "30.00")
        self.assertEqual(fila_caja["saldo_periodo"], "20.00")

        resp_detalle = self.client.get(
            reverse("reportes:movimientos_cuenta_json"),
            {
                "fecha_desde": "2026-12-01",
                "fecha_hasta": "2026-12-31",
                "cuenta_id": self.caja.id,
            },
        )
        self.assertEqual(resp_detalle.status_code, 200)
        detalle = resp_detalle.json()
        self.assertEqual(detalle["modo"], "detalle")
        self.assertEqual(detalle["saldo_anterior"], "100.00")
        self.assertEqual(detalle["totales"]["movimientos"], 2)
        self.assertEqual(detalle["data"][0]["saldo"], "150.00")
        self.assertEqual(detalle["data"][1]["saldo"], "120.00")
        self.assertEqual(detalle["totales"]["saldo_final"], "120.00")

        resp_mala = self.client.get(
            reverse("reportes:movimientos_cuenta_json"),
            {"cuenta_id": "abc"},
        )
        self.assertEqual(resp_mala.status_code, 400)
        self.assertIn("cuenta_id", resp_mala.json()["errores"])

    def test_resumen_ingresos_gastos_y_permiso_consulta(self):
        self.crear_movimiento(
            "AJU-2026-00001", date(2026, 11, 15), self.ingreso, Decimal("0.00"), Decimal("80.00")
        )
        self.crear_movimiento(
            "AJU-2026-00002", date(2026, 12, 10), self.ingreso, Decimal("0.00"), Decimal("120.00")
        )
        self.crear_movimiento(
            "AJU-2026-00003", date(2026, 12, 12), self.gasto, Decimal("45.00"), Decimal("0.00")
        )

        consulta = Usuario.objects.create_user(
            username="consulta_reportes",
            password=secrets.token_urlsafe(16),
            rol=Usuario.Rol.CONSULTA,
        )
        self.client.force_login(consulta)

        resp = self.client.get(
            reverse("reportes:resumen_ingresos_gastos_json"),
            {"fecha_desde": "2026-11-01", "fecha_hasta": "2026-12-31"},
        )
        self.assertEqual(resp.status_code, 200)
        cuerpo = resp.json()
        self.assertEqual(cuerpo["totales"]["total_ingresos"], "200.00")
        self.assertEqual(cuerpo["totales"]["total_gastos"], "45.00")
        self.assertEqual(cuerpo["totales"]["resultado_neto"], "155.00")
        self.assertEqual(
            [m["mes"] for m in cuerpo["serie_mensual"]],
            ["2026-11", "2026-12"],
        )
        self.assertEqual(cuerpo["serie_mensual"][0]["ingresos"], "80.00")
        self.assertEqual(cuerpo["serie_mensual"][1]["neto"], "75.00")
