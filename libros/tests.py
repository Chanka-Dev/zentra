import re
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


class LibroPaginasViewTests(TestCase):
    paginas = ("libros:diario", "libros:mayor")

    def test_anonimos_son_redirigidos_al_login_en_ambas_paginas(self):
        for ruta_pagina in self.paginas:
            with self.subTest(pagina=ruta_pagina):
                url = reverse(ruta_pagina)

                respuesta = self.client.get(url)

                self.assertRedirects(
                    respuesta,
                    f"{reverse('login')}?next={url}",
                    fetch_redirect_response=False,
                )

    def test_roles_de_lectura_y_superusuario_pueden_ver_ambas_paginas(self):
        for rol in (
            Usuario.Rol.ADMIN,
            Usuario.Rol.CONTADOR,
            Usuario.Rol.CONSULTA,
        ):
            usuario = Usuario.objects.create_user(
                username=f"libros_{rol}",
                rol=rol,
            )
            self.client.force_login(usuario)
            for ruta_pagina in self.paginas:
                with self.subTest(rol=rol, pagina=ruta_pagina):
                    self.assertEqual(self.client.get(reverse(ruta_pagina)).status_code, 200)

        superusuario = Usuario.objects.create_superuser(
            username="libros_superusuario",
            password=secrets.token_urlsafe(16),
        )
        self.client.force_login(superusuario)
        for ruta_pagina in self.paginas:
            with self.subTest(rol="superusuario", pagina=ruta_pagina):
                self.assertEqual(self.client.get(reverse(ruta_pagina)).status_code, 200)

    def test_rol_no_permitido_recibe_403_en_ambas_paginas(self):
        usuario = Usuario.objects.create_user(
            username="libros_sin_permiso",
            rol="sin_permiso",
        )
        self.client.force_login(usuario)

        for ruta_pagina in self.paginas:
            with self.subTest(pagina=ruta_pagina):
                self.assertEqual(self.client.get(reverse(ruta_pagina)).status_code, 403)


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
        self.cuenta_otra = PlanCuenta.objects.create(
            codigo="8.2.01",
            nombre="Banco libro mayor",
            tipo_cuenta=TipoCuentaChoices.ACTIVO,
            subtipo="detalle",
            nivel=3,
            acepta_movimientos=True,
            activa=True,
            naturaleza=NaturalezaCuentaChoices.DEUDORA,
        )
        self.client.force_login(self.usuario)

    def test_paginas_libros_exponen_urls_de_datos(self):
        paginas = (
            ("libros:diario", "libro-diario", "libros:diario_json"),
            ("libros:mayor", "libro-mayor", "libros:mayor_json"),
        )

        for ruta_pagina, id_contenedor, ruta_datos in paginas:
            with self.subTest(pagina=ruta_pagina):
                respuesta = self.client.get(reverse(ruta_pagina))
                contenido = respuesta.content.decode()

                self.assertEqual(respuesta.status_code, 200)
                self.assertContains(
                    respuesta,
                    f'id="{id_contenedor}"',
                )
                self.assertContains(respuesta, f'data-url-datos="{reverse(ruta_datos)}"')
                if ruta_pagina == "libros:mayor":
                    self.assertContains(
                        respuesta,
                        f'data-url-cuentas="{reverse("comprobantes:cuentas_json")}"',
                    )
                self.assertIn("script-src 'self'", respuesta["Content-Security-Policy"])
                self.assertIn("style-src 'self'", respuesta["Content-Security-Policy"])
                self.assertRegex(
                    contenido,
                    rf'<a\s+class="nav-link text-white active"\s+'
                    rf'href="{re.escape(reverse(ruta_pagina))}"\s+'
                    r'aria-current="page"\s*>',
                )
                boton_contabilidad = re.search(
                    r'<button\b(?=[^>]*data-bs-target="#contabilidadSubmenu")([^>]*)>',
                    contenido,
                )
                self.assertIsNotNone(boton_contabilidad)
                atributos_boton = boton_contabilidad.group(1)
                self.assertIn('aria-expanded="true"', atributos_boton)
                clases_boton = re.search(r'\bclass="([^"]*)"', atributos_boton)
                self.assertIsNotNone(clases_boton)
                self.assertNotIn("collapsed", clases_boton.group(1).split())
                self.assertRegex(
                    contenido,
                    r'<div class="collapse app-submenu show" id="contabilidadSubmenu">',
                )
                for atributos, contenido_script in re.findall(
                    r"<script\b([^>]*)>([\s\S]*?)</script\s*>",
                    contenido,
                    re.IGNORECASE,
                ):
                    with self.subTest(pagina=ruta_pagina, script=atributos):
                        self.assertRegex(atributos, r"\bsrc\s*=")
                        self.assertEqual(contenido_script.strip(), "")
                self.assertNotRegex(
                    contenido,
                    r"<style\b[^>]*>[\s\S]*?</style\s*>"
                    r"|\sstyle\s*=",
                )

    def crear_comprobante(self, fecha, estado, numero, tipo=TipoComprobanteChoices.INGRESO):
        comprobante = Comprobante.objects.create(
            numero=numero,
            correlativo=int(numero[-5:]),
            gestion=fecha.year,
            tipo=tipo,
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

    def crear_movimiento_mayor(
        self, fecha, numero, cuenta, debe, haber, estado=EstadoComprobanteChoices.CONFIRMADO
    ):
        total = max(debe, haber)
        comprobante = Comprobante.objects.create(
            numero=numero,
            correlativo=int(numero[-5:]),
            gestion=fecha.year,
            tipo=TipoComprobanteChoices.INGRESO,
            fecha=fecha,
            concepto=f"Concepto {numero}",
            referencia=f"REF-{numero[-5:]}",
            estado=estado,
            total_debe=total,
            total_haber=total,
            creado_por=self.usuario,
            confirmado_por=self.usuario if estado == EstadoComprobanteChoices.CONFIRMADO else None,
        )
        contrapartida = (
            self.cuenta_debe if cuenta == self.cuenta_haber else self.cuenta_haber
        )
        ComprobanteLinea.objects.create(
            comprobante=comprobante,
            orden=1,
            cuenta=cuenta,
            descripcion=f"Movimiento de {cuenta.nombre}",
            debe=debe,
            haber=haber,
        )
        ComprobanteLinea.objects.create(
            comprobante=comprobante,
            orden=2,
            cuenta=contrapartida,
            descripcion="Contrapartida",
            debe=haber,
            haber=debe,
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

    def test_filtra_por_tipo_comprobante_y_rechaza_tipo_invalido(self):
        ingreso = self.crear_comprobante(
            date(2026, 12, 12),
            EstadoComprobanteChoices.CONFIRMADO,
            "ING-2026-00010",
            tipo=TipoComprobanteChoices.INGRESO,
        )
        self.crear_comprobante(
            date(2026, 12, 12),
            EstadoComprobanteChoices.CONFIRMADO,
            "EGR-2026-00010",
            tipo=TipoComprobanteChoices.EGRESO,
        )

        ok = self.client.get(
            reverse("libros:diario_json"),
            {
                "fecha_desde": "2026-12-12",
                "fecha_hasta": "2026-12-12",
                "tipo": TipoComprobanteChoices.INGRESO,
            },
        )
        self.assertEqual(ok.status_code, 200)
        self.assertEqual([fila["id"] for fila in ok.json()["data"]], [ingreso.id])

        invalido = self.client.get(
            reverse("libros:diario_json"),
            {"fecha_desde": "2026-12-12", "fecha_hasta": "2026-12-12", "tipo": "inexistente"},
        )
        self.assertEqual(invalido.status_code, 400)
        self.assertIn("tipo", invalido.json()["errores"])

    def test_diario_ordena_lineas_debe_antes_que_haber(self):
        comp = Comprobante.objects.create(
            numero="TRA-2026-00099",
            correlativo=99,
            gestion=2026,
            tipo=TipoComprobanteChoices.TRASPASO,
            fecha=date(2026, 12, 15),
            concepto="Asiento desordenado",
            estado=EstadoComprobanteChoices.CONFIRMADO,
            total_debe=Decimal("100.00"),
            total_haber=Decimal("100.00"),
            creado_por=self.usuario,
            confirmado_por=self.usuario,
        )
        ComprobanteLinea.objects.create(
            comprobante=comp,
            orden=1,
            cuenta=self.cuenta_haber,
            descripcion="Linea haber primero",
            debe=Decimal("0.00"),
            haber=Decimal("100.00"),
        )
        ComprobanteLinea.objects.create(
            comprobante=comp,
            orden=2,
            cuenta=self.cuenta_debe,
            descripcion="Linea debe despues",
            debe=Decimal("100.00"),
            haber=Decimal("0.00"),
        )

        resp = self.client.get(
            reverse("libros:diario_json"),
            {"fecha_desde": "2026-12-15", "fecha_hasta": "2026-12-15"},
        )
        self.assertEqual(resp.status_code, 200)
        lineas = resp.json()["data"][0]["lineas"]
        self.assertGreater(Decimal(lineas[0]["debe"]), Decimal("0.00"))
        self.assertGreater(Decimal(lineas[1]["haber"]), Decimal("0.00"))

    def test_endpoint_requiere_autenticacion(self):
        self.client.logout()

        respuesta = self.client.get(reverse("libros:diario_json"))

        self.assertEqual(respuesta.status_code, 401)

    def test_rol_no_permitido_recibe_403_en_ambas_apis(self):
        usuario = Usuario.objects.create_user(
            username="libros_api_sin_permiso",
            rol="sin_permiso",
        )
        self.client.force_login(usuario)

        for ruta_api in ("libros:diario_json", "libros:mayor_json"):
            with self.subTest(api=ruta_api):
                self.assertEqual(self.client.get(reverse(ruta_api)).status_code, 403)

    def test_mayor_filtra_cuenta_y_periodo_y_acumula_saldo_anterior(self):
        self.crear_movimiento_mayor(
            date(2026, 11, 30),
            "ING-2026-00001",
            self.cuenta_debe,
            Decimal("100.00"),
            Decimal("0.00"),
        )
        self.crear_movimiento_mayor(
            date(2026, 12, 10),
            "ING-2026-00002",
            self.cuenta_debe,
            Decimal("0.00"),
            Decimal("20.00"),
        )
        self.crear_movimiento_mayor(
            date(2026, 12, 10),
            "ING-2026-00003",
            self.cuenta_debe,
            Decimal("50.00"),
            Decimal("0.00"),
        )
        self.crear_movimiento_mayor(
            date(2026, 12, 11),
            "ING-2026-00004",
            self.cuenta_otra,
            Decimal("30.00"),
            Decimal("0.00"),
        )
        self.crear_movimiento_mayor(
            date(2026, 12, 12),
            "ING-2026-00005",
            self.cuenta_debe,
            Decimal("75.00"),
            Decimal("0.00"),
            estado=EstadoComprobanteChoices.BORRADOR,
        )

        respuesta = self.client.get(
            reverse("libros:mayor_json"),
            {
                "cuenta_id": self.cuenta_debe.id,
                "fecha_desde": "2026-12-01",
                "fecha_hasta": "2026-12-31",
            },
        )

        self.assertEqual(respuesta.status_code, 200)
        cuerpo = respuesta.json()
        self.assertEqual(cuerpo["saldo_anterior"], "100.00")
        self.assertEqual(
            [movimiento["saldo_acumulado"] for movimiento in cuerpo["data"]],
            ["80.00", "130.00"],
        )
        self.assertEqual(cuerpo["data"][0]["referencia"], "REF-00002")
        self.assertEqual(
            cuerpo["totales"],
            {
                "movimientos": 2,
                "total_debe": "50.00",
                "total_haber": "20.00",
                "saldo_final": "130.00",
            },
        )

    def test_mayor_calcula_saldo_de_cuenta_acreedora(self):
        self.crear_movimiento_mayor(
            date(2026, 12, 10),
            "ING-2026-00001",
            self.cuenta_haber,
            Decimal("0.00"),
            Decimal("200.00"),
        )
        self.crear_movimiento_mayor(
            date(2026, 12, 11),
            "ING-2026-00002",
            self.cuenta_haber,
            Decimal("30.00"),
            Decimal("0.00"),
        )

        respuesta = self.client.get(
            reverse("libros:mayor_json"),
            {
                "cuenta_id": self.cuenta_haber.id,
                "fecha_desde": "2026-12-01",
                "fecha_hasta": "2026-12-31",
            },
        )

        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(
            [movimiento["saldo_acumulado"] for movimiento in respuesta.json()["data"]],
            ["200.00", "170.00"],
        )

    def test_mayor_rechaza_cuenta_invalida_o_agrupadora(self):
        cuenta_agrupadora = PlanCuenta.objects.create(
            codigo="8.1",
            nombre="Grupo mayor",
            tipo_cuenta=TipoCuentaChoices.ACTIVO,
            subtipo="grupo",
            nivel=2,
            acepta_movimientos=False,
            activa=True,
            naturaleza=NaturalezaCuentaChoices.DEUDORA,
        )

        for cuenta_id in ("invalido", str(cuenta_agrupadora.id), "999999"):
            with self.subTest(cuenta_id=cuenta_id):
                respuesta = self.client.get(
                    reverse("libros:mayor_json"),
                    {"cuenta_id": cuenta_id},
                )

                self.assertEqual(respuesta.status_code, 400)
                self.assertIn("cuenta_id", respuesta.json()["errores"])
