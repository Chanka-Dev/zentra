
import secrets
from datetime import date
from decimal import Decimal
from html.parser import HTMLParser

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from cartera.models import Cliente, Proveedor
from comprobantes.models import (
    Comprobante,
    ComprobanteLinea,
    EstadoComprobanteChoices,
    TipoComprobanteChoices,
)
from cuentas.models import NaturalezaCuentaChoices, PlanCuenta, TipoCuentaChoices
from operaciones.models import Compra, EstadoCompraChoices, EstadoVentaChoices, Venta

Usuario = get_user_model()


class EnlacesActivosParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.enlaces_activos = []

    def handle_starttag(self, tag, attrs):
        if tag != "a":
            return
        atributos = dict(attrs)
        if (
            "active" in atributos.get("class", "").split()
            and atributos.get("aria-current") == "page"
        ):
            self.enlaces_activos.append(atributos.get("href"))


class ReportesVistasTests(TestCase):
    paginas = (
        ("balance_general", "balance_general_json", ("fecha",)),
        ("estado_resultados", "estado_resultados_json", ("fecha_desde", "fecha_hasta")),
        (
            "comprobantes",
            "comprobantes_json",
            ("fecha_desde", "fecha_hasta", "tipo", "estado", "q"),
        ),
        (
            "movimientos_cuenta",
            "movimientos_cuenta_json",
            ("cuenta_id", "fecha_desde", "fecha_hasta"),
        ),
        (
            "resumen_ingresos_gastos",
            "resumen_ingresos_gastos_json",
            ("fecha_desde", "fecha_hasta"),
        ),
        ("iva", "iva_json", ("mes", "anio")),
        ("it", "it_json", ("mes", "anio")),
    )

    def test_paginas_reportes_permiten_roles_lectura_y_conectan_sus_apis(self):
        for rol in (
            Usuario.Rol.ADMIN,
            Usuario.Rol.CONTADOR,
            Usuario.Rol.CONSULTA,
        ):
            usuario = Usuario.objects.create_user(
                username=f"reportes_{rol}",
                password=secrets.token_urlsafe(16),
                rol=rol,
            )
            self.client.force_login(usuario)
            for pagina, api, filtros in self.paginas:
                with self.subTest(rol=rol, pagina=pagina):
                    respuesta = self.client.get(reverse(f"reportes:{pagina}"))
                    url_api = reverse(f"reportes:{api}")
                    self.assertEqual(respuesta.status_code, 200)
                    self.assertEqual(
                        respuesta.context["url_api"],
                        url_api,
                    )
                    self.assertContains(
                        respuesta,
                        f'data-url-datos="{url_api}"',
                    )
                    self.assertContains(respuesta, 'data-filtros')
                    for filtro in filtros:
                        self.assertContains(respuesta, f'name="{filtro}"')
                    self.assertContains(respuesta, 'role="status"')
                    self.assertContains(respuesta, "Cargando reporte")
                    self.assertContains(respuesta, "data-resultados hidden")
                    self.assertIn("script-src 'self'", respuesta["Content-Security-Policy"])
                    self.assertIn("style-src 'self'", respuesta["Content-Security-Policy"])
                    self.assertNotRegex(
                        respuesta.content.decode(),
                        r"<script\b(?![^>]*\bsrc\s*=)[^>]*>[\s\S]*?</script\s*>"
                        r"|<script\b[^>]*>[^<]*[^<\s][\s\S]*?</script\s*>"
                        r"|<style\b[^>]*>[\s\S]*?</style\s*>"
                        r"|\sstyle\s*=",
                    )
                    self.assertContains(respuesta, 'aria-current="page"')
                    parser = EnlacesActivosParser()
                    parser.feed(respuesta.content.decode())
                    self.assertEqual(
                        parser.enlaces_activos,
                        [reverse(f"reportes:{pagina}")],
                    )
                    if pagina == "movimientos_cuenta":
                        self.assertContains(
                            respuesta,
                            f'data-url-cuentas="{reverse("comprobantes:cuentas_json")}"',
                        )
                    if pagina in ("iva", "it"):
                        anio_actual = respuesta.context["anio_actual"]
                        self.assertContains(respuesta, f'value="{anio_actual}" selected')
                        self.assertContains(respuesta, f">{anio_actual}</option>")

    def test_pagina_reporte_rechaza_rol_no_autorizado(self):
        usuario = Usuario.objects.create_user(
            username="sin_permiso_reportes",
            password=secrets.token_urlsafe(16),
            rol="sin_permiso",
        )
        self.client.force_login(usuario)

        respuesta = self.client.get(reverse("reportes:estado_resultados"))

        self.assertEqual(respuesta.status_code, 403)

    def test_paginas_reportes_permiten_superusuario(self):
        usuario = Usuario.objects.create_user(
            username="superuser_reportes",
            password=secrets.token_urlsafe(16),
            is_superuser=True,
        )
        self.client.force_login(usuario)

        for pagina, _, _ in self.paginas:
            with self.subTest(pagina=pagina):
                respuesta = self.client.get(reverse(f"reportes:{pagina}"))
                self.assertEqual(respuesta.status_code, 200)

    def test_paginas_reportes_redirigen_usuario_anonimo_a_login(self):
        for pagina, _, _ in self.paginas:
            with self.subTest(pagina=pagina):
                respuesta = self.client.get(reverse(f"reportes:{pagina}"))
                self.assertEqual(respuesta.status_code, 302)
                self.assertEqual(respuesta.url.split("?", 1)[0], reverse("login"))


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

    def test_estado_resultados_responde_sin_datos(self):
        respuesta = self.client.get(
            reverse("reportes:estado_resultados_json"),
            {"fecha_desde": "2026-12-01", "fecha_hasta": "2026-12-31"},
        )

        self.assertEqual(respuesta.status_code, 200)
        cuerpo = respuesta.json()
        self.assertTrue(cuerpo["ok"])
        self.assertEqual(cuerpo["ingresos"], {"data": [], "total": "0.00"})
        self.assertEqual(cuerpo["gastos"], {"data": [], "total": "0.00"})
        self.assertEqual(cuerpo["utilidad_antes_impuestos"], "0.00")
        self.assertEqual(cuerpo["iue"], "0.00")
        self.assertEqual(cuerpo["utilidad_neta"], "0.00")

    def test_apis_restantes_responden_sin_datos(self):
        consultas = (
            ("reportes:balance_general_json", {"fecha": "2026-12-31"}),
            (
                "reportes:comprobantes_json",
                {"fecha_desde": "2026-12-01", "fecha_hasta": "2026-12-31"},
            ),
            (
                "reportes:movimientos_cuenta_json",
                {"fecha_desde": "2026-12-01", "fecha_hasta": "2026-12-31"},
            ),
            (
                "reportes:resumen_ingresos_gastos_json",
                {"fecha_desde": "2026-12-01", "fecha_hasta": "2026-12-31"},
            ),
        )
        for nombre, parametros in consultas:
            with self.subTest(endpoint=nombre):
                respuesta = self.client.get(reverse(nombre), parametros)
                self.assertEqual(respuesta.status_code, 200)
                cuerpo = respuesta.json()
                self.assertTrue(cuerpo["ok"])
                if nombre == "reportes:balance_general_json":
                    for grupo in ("activo", "pasivo", "patrimonio"):
                        self.assertEqual(cuerpo[grupo], {"data": [], "total": "0.00"})
                    self.assertEqual(cuerpo["resultado_ejercicio"], "0.00")
                    self.assertEqual(
                        cuerpo["total_pasivo_mas_patrimonio_y_resultado"],
                        "0.00",
                    )
                    self.assertTrue(cuerpo["balance_verificacion"])
                elif nombre == "reportes:comprobantes_json":
                    self.assertEqual(cuerpo["data"], [])
                    self.assertEqual(
                        cuerpo["totales"],
                        {
                            "comprobantes": 0,
                            "confirmados": 0,
                            "borradores": 0,
                            "anulados": 0,
                            "total_debe": "0.00",
                            "total_haber": "0.00",
                        },
                    )
                elif nombre == "reportes:movimientos_cuenta_json":
                    self.assertEqual(cuerpo["modo"], "resumen")
                    self.assertEqual(cuerpo["data"], [])
                    self.assertEqual(cuerpo["totales"]["cuentas"], 0)
                    self.assertEqual(cuerpo["totales"]["movimientos"], 0)
                else:
                    self.assertEqual(cuerpo["ingresos"], {"data": [], "total": "0.00"})
                    self.assertEqual(cuerpo["gastos"], {"data": [], "total": "0.00"})
                    self.assertEqual(cuerpo["serie_mensual"], [])
                    self.assertEqual(
                        cuerpo["totales"],
                        {
                            "total_ingresos": "0.00",
                            "total_gastos": "0.00",
                            "resultado_neto": "0.00",
                        },
                    )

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
            "reportes:estado_resultados_json",
            "reportes:comprobantes_json",
            "reportes:movimientos_cuenta_json",
            "reportes:resumen_ingresos_gastos_json",
        ):
            with self.subTest(endpoint=nombre):
                respuesta = self.client.get(reverse(nombre))
                self.assertEqual(respuesta.status_code, 401)

    def test_apis_rechazan_rol_no_autorizado(self):
        usuario = Usuario.objects.create_user(
            username="sin_permiso_api_reportes",
            password=secrets.token_urlsafe(16),
            rol="sin_permiso",
        )
        self.client.force_login(usuario)

        for _, api, _ in ReportesVistasTests.paginas:
            with self.subTest(endpoint=api):
                respuesta = self.client.get(reverse(f"reportes:{api}"))
                self.assertEqual(respuesta.status_code, 403)
                self.assertFalse(respuesta.json()["ok"])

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
        self.assertEqual(data["totales"]["total_debe"], "100.00")
        self.assertEqual(data["totales"]["total_haber"], "100.00")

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
        self.assertEqual(resp_filtro.json()["totales"]["total_debe"], "30.00")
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

    def test_reporte_comprobantes_excluye_anulados_de_totales_generales(self):
        self.crear_movimiento(
            "AJU-2026-00001", date(2026, 12, 5), self.caja, Decimal("100.00"), Decimal("0.00")
        )
        self.crear_movimiento(
            "AJU-2026-00002",
            date(2026, 12, 6),
            self.gasto,
            Decimal("40.00"),
            Decimal("0.00"),
            EstadoComprobanteChoices.ANULADO,
        )

        resp_todos = self.client.get(
            reverse("reportes:comprobantes_json"),
            {"fecha_desde": "2026-12-01", "fecha_hasta": "2026-12-31"},
        )
        self.assertEqual(resp_todos.status_code, 200)
        totales = resp_todos.json()["totales"]
        self.assertEqual(totales["comprobantes"], 2)
        self.assertEqual(totales["confirmados"], 1)
        self.assertEqual(totales["anulados"], 1)
        self.assertEqual(totales["total_debe"], "100.00")
        self.assertEqual(totales["total_haber"], "100.00")

        resp_anulados = self.client.get(
            reverse("reportes:comprobantes_json"),
            {
                "fecha_desde": "2026-12-01",
                "fecha_hasta": "2026-12-31",
                "estado": EstadoComprobanteChoices.ANULADO,
            },
        )
        self.assertEqual(resp_anulados.status_code, 200)
        self.assertEqual(resp_anulados.json()["totales"]["total_debe"], "40.00")
        self.assertEqual(resp_anulados.json()["totales"]["total_haber"], "40.00")

    def test_balance_general_contra_cuenta_patrimonio_mantiene_ecuacion(self):
        perdidas_acumuladas = PlanCuenta.objects.get(codigo="3.4")
        self.crear_movimiento(
            "AJU-2026-00001", date(2026, 12, 1), self.caja, Decimal("500.00"), Decimal("0.00")
        )
        self.crear_movimiento(
            "AJU-2026-00002",
            date(2026, 12, 2),
            perdidas_acumuladas,
            Decimal("100.00"),
            Decimal("0.00"),
        )

        respuesta = self.client.get(
            reverse("reportes:balance_general_json"), {"fecha": "2026-12-31"}
        )

        self.assertEqual(respuesta.status_code, 200)
        cuerpo = respuesta.json()
        self.assertEqual(cuerpo["activo"]["total"], "400.00")
        self.assertEqual(cuerpo["patrimonio"]["total"], "400.00")
        fila_perdida = next(
            fila for fila in cuerpo["patrimonio"]["data"] if fila["codigo"] == "3.4"
        )
        self.assertEqual(fila_perdida["saldo"], "-100.00")
        self.assertEqual(cuerpo["total_pasivo_mas_patrimonio_y_resultado"], "400.00")
        self.assertTrue(cuerpo["balance_verificacion"])

    def test_reporte_iva_debito_credito_saldos_y_validaciones(self):
        cliente = Cliente.objects.create(codigo="CLI-IVA-1", nombre="Cliente IVA")
        proveedor = Proveedor.objects.create(codigo="PRV-IVA-1", nombre="Proveedor IVA")

        # Venta facturada completada (incluye en débito fiscal)
        Venta.objects.create(
            numero="VTA-2026-90001",
            correlativo=90001,
            gestion=2026,
            cliente=cliente,
            fecha=date(2026, 12, 10),
            con_factura=True,
            subtotal_neto=Decimal("870.00"),
            debito_fiscal_iva=Decimal("130.00"),
            impuesto_it=Decimal("30.00"),
            total=Decimal("1000.00"),
            estado=EstadoVentaChoices.COMPLETADA,
            creado_por=self.usuario,
        )
        # Venta sin factura y venta anulada (no deben entrar)
        Venta.objects.create(
            numero="VTA-2026-90002",
            correlativo=90002,
            gestion=2026,
            cliente=cliente,
            fecha=date(2026, 12, 11),
            con_factura=False,
            subtotal_neto=Decimal("500.00"),
            total=Decimal("500.00"),
            estado=EstadoVentaChoices.COMPLETADA,
            creado_por=self.usuario,
        )
        Venta.objects.create(
            numero="VTA-2026-90003",
            correlativo=90003,
            gestion=2026,
            cliente=cliente,
            fecha=date(2026, 12, 12),
            con_factura=True,
            debito_fiscal_iva=Decimal("65.00"),
            impuesto_it=Decimal("15.00"),
            total=Decimal("500.00"),
            estado=EstadoVentaChoices.ANULADA,
            creado_por=self.usuario,
        )
        # Compra recibida con factura (crédito fiscal menor -> saldo a pagar)
        Compra.objects.create(
            numero="COMP-2026-90001",
            correlativo=90001,
            gestion=2026,
            proveedor=proveedor,
            fecha=date(2026, 12, 15),
            numero_factura="FAC-100",
            con_factura=True,
            subtotal_neto=Decimal("435.00"),
            credito_fiscal_iva=Decimal("65.00"),
            total=Decimal("500.00"),
            estado=EstadoCompraChoices.RECIBIDA,
            creado_por=self.usuario,
        )
        # Compra pendiente y anulada (excluidas)
        Compra.objects.create(
            numero="COMP-2026-90002",
            correlativo=90002,
            gestion=2026,
            proveedor=proveedor,
            fecha=date(2026, 12, 16),
            con_factura=True,
            credito_fiscal_iva=Decimal("26.00"),
            total=Decimal("200.00"),
            estado=EstadoCompraChoices.PENDIENTE,
            creado_por=self.usuario,
        )

        # Mes con saldo a pagar
        resp = self.client.get(reverse("reportes:iva_json"), {"mes": 12, "anio": 2026})
        self.assertEqual(resp.status_code, 200)
        body = resp.json()
        self.assertEqual(body["debito_fiscal"]["total"], "130.00")
        self.assertEqual(body["credito_fiscal"]["total"], "65.00")
        self.assertEqual(body["saldo_iva"], "65.00")
        self.assertEqual(body["tipo_saldo"], "a_pagar")
        self.assertEqual(len(body["debito_fiscal"]["data"]), 1)
        self.assertEqual(len(body["credito_fiscal"]["data"]), 1)

        # Compra adicional en noviembre para validar saldo a favor
        Compra.objects.create(
            numero="COMP-2026-90003",
            correlativo=90003,
            gestion=2026,
            proveedor=proveedor,
            fecha=date(2026, 11, 10),
            numero_factura="FAC-NOV",
            con_factura=True,
            subtotal_neto=Decimal("174.00"),
            credito_fiscal_iva=Decimal("26.00"),
            total=Decimal("200.00"),
            estado=EstadoCompraChoices.RECIBIDA,
            creado_por=self.usuario,
        )
        resp_favor = self.client.get(reverse("reportes:iva_json"), {"mes": 11, "anio": 2026})
        self.assertEqual(resp_favor.status_code, 200)
        body_favor = resp_favor.json()
        self.assertEqual(body_favor["saldo_iva"], "-26.00")
        self.assertEqual(body_favor["saldo_iva_absoluto"], "26.00")
        self.assertEqual(body_favor["tipo_saldo"], "a_favor")

        # Periodo inválido
        resp_err = self.client.get(reverse("reportes:iva_json"), {"mes": 13, "anio": 1990})
        self.assertEqual(resp_err.status_code, 400)
        self.assertIn("mes", resp_err.json()["errores"])
        self.assertIn("anio", resp_err.json()["errores"])

    def test_reporte_it_calcula_acumulado_y_excluye_anuladas_o_sin_factura(self):
        cliente = Cliente.objects.create(codigo="CLI-IT-1", nombre="Cliente IT")
        Venta.objects.create(
            numero="VTA-2026-91001",
            correlativo=91001,
            gestion=2026,
            cliente=cliente,
            fecha=date(2026, 12, 8),
            con_factura=True,
            subtotal_neto=Decimal("870.00"),
            debito_fiscal_iva=Decimal("130.00"),
            impuesto_it=Decimal("30.00"),
            total=Decimal("1000.00"),
            estado=EstadoVentaChoices.COMPLETADA,
            creado_por=self.usuario,
        )
        Venta.objects.create(
            numero="VTA-2026-91002",
            correlativo=91002,
            gestion=2026,
            cliente=cliente,
            fecha=date(2026, 12, 9),
            con_factura=False,
            impuesto_it=Decimal("0.00"),
            total=Decimal("400.00"),
            estado=EstadoVentaChoices.COMPLETADA,
            creado_por=self.usuario,
        )
        Venta.objects.create(
            numero="VTA-2026-91003",
            correlativo=91003,
            gestion=2026,
            cliente=cliente,
            fecha=date(2026, 12, 10),
            con_factura=True,
            impuesto_it=Decimal("15.00"),
            total=Decimal("500.00"),
            estado=EstadoVentaChoices.ANULADA,
            creado_por=self.usuario,
        )

        resp = self.client.get(reverse("reportes:it_json"), {"mes": 12, "anio": 2026})
        self.assertEqual(resp.status_code, 200)
        body = resp.json()
        self.assertEqual(body["totales"]["transacciones"], 1)
        self.assertEqual(body["totales"]["base_imponible"], "1000.00")
        self.assertEqual(body["totales"]["it_acumulado"], "30.00")
