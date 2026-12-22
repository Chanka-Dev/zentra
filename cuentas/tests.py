import json
import re

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import NaturalezaCuentaChoices, PlanCuenta, TipoCuentaChoices

Usuario = get_user_model()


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


class PlanCuentasViewTests(TestCase):
    def test_permisos_por_rol_en_pagina_plan_cuentas(self):
        url = reverse("cuentas:plan_cuentas")
        for rol, puede_editar in (
            (Usuario.Rol.ADMIN, True),
            (Usuario.Rol.CONTADOR, True),
            (Usuario.Rol.CONSULTA, False),
        ):
            with self.subTest(rol=rol):
                usuario = Usuario.objects.create_user(
                    username=f"plan_cuentas_{rol}",
                    rol=rol,
                )
                self.client.force_login(usuario)

                respuesta = self.client.get(url)

                self.assertEqual(respuesta.status_code, 200)
                self.assertEqual(respuesta.context["puede_editar"], puede_editar)

        usuario_sin_rol = Usuario.objects.create_user(
            username="plan_cuentas_sin_rol",
            rol="sin_permiso",
        )
        self.client.force_login(usuario_sin_rol)

        respuesta = self.client.get(url)

        self.assertEqual(respuesta.status_code, 403)

    def test_usuario_anonimo_es_redirigido_al_login(self):
        url = reverse("cuentas:plan_cuentas")

        respuesta = self.client.get(url)

        self.assertRedirects(
            respuesta,
            f"{reverse('login')}?next={url}",
            fetch_redirect_response=False,
        )

    def test_contexto_de_la_pagina_se_serializa_en_json_script(self):
        usuario = Usuario.objects.create_user(
            username="plan_cuentas_contexto",
            rol=Usuario.Rol.CONSULTA,
        )
        self.client.force_login(usuario)

        respuesta = self.client.get(reverse("cuentas:plan_cuentas"))
        scripts = {
            "plan-cuentas-urls": respuesta.context["urls_plan_cuentas"],
            "plan-cuentas-tipos": respuesta.context["tipos_cuenta"],
            "plan-cuentas-subtipos": respuesta.context["subtipos"],
            "plan-cuentas-naturalezas": respuesta.context["naturalezas"],
            "plan-cuentas-puede-editar": respuesta.context["puede_editar"],
        }
        contenido = respuesta.content.decode()

        self.assertEqual(respuesta.status_code, 200)
        for script_id, valor_esperado in scripts.items():
            with self.subTest(script_id=script_id):
                patron = (
                    rf'<script id="{re.escape(script_id)}" type="application/json">'
                    rf"(.*?)</script>"
                )
                coincidencia = re.search(patron, contenido)
                self.assertIsNotNone(coincidencia)
                valor_serializado = json.loads(coincidencia.group(1))
                self.assertEqual(
                    valor_serializado,
                    json.loads(json.dumps(valor_esperado)),
                )

    def test_superusuario_con_rol_consulta_puede_editar_plan_cuentas(self):
        usuario = Usuario.objects.create_user(
            username="superuser_consulta_cuentas",
            rol=Usuario.Rol.CONSULTA,
            is_superuser=True,
        )
        self.client.force_login(usuario)

        respuesta = self.client.get(reverse("cuentas:plan_cuentas"))

        self.assertEqual(respuesta.status_code, 200)
        self.assertTrue(respuesta.context["puede_editar"])
        self.assertIn("Acciones", respuesta.context["encabezados_tabla"])

    def test_no_permite_alterar_atributos_contables_de_cuenta_con_movimientos(self):
        from datetime import date
        from decimal import Decimal

        from comprobantes.models import (
            Comprobante,
            ComprobanteLinea,
            EstadoComprobanteChoices,
            TipoComprobanteChoices,
        )

        contador = Usuario.objects.create_user(
            username="contador_edicion_cuenta",
            rol=Usuario.Rol.CONTADOR,
        )
        caja = PlanCuenta.objects.get(codigo="1.1.1.01")
        capital = PlanCuenta.objects.get(codigo="3.1")
        comprobante = Comprobante.objects.create(
            numero="APE-2026-90001",
            correlativo=90001,
            gestion=2026,
            tipo=TipoComprobanteChoices.APERTURA,
            fecha=date(2026, 12, 1),
            concepto="Asiento prueba bloqueo edición",
            estado=EstadoComprobanteChoices.CONFIRMADO,
            total_debe=Decimal("100.00"),
            total_haber=Decimal("100.00"),
            creado_por=contador,
            confirmado_por=contador,
        )
        ComprobanteLinea.objects.create(
            comprobante=comprobante,
            orden=1,
            cuenta=caja,
            debe=Decimal("100.00"),
            haber=Decimal("0.00"),
        )
        ComprobanteLinea.objects.create(
            comprobante=comprobante,
            orden=2,
            cuenta=capital,
            debe=Decimal("0.00"),
            haber=Decimal("100.00"),
        )

        self.client.force_login(contador)
        url_editar = reverse("cuentas:plan_cuenta_editar", args=[caja.pk])
        base = {
            "codigo": caja.codigo,
            "nombre": caja.nombre,
            "tipo_cuenta": caja.tipo_cuenta,
            "subtipo": caja.subtipo,
            "nivel": caja.nivel,
            "acepta_movimientos": True,
            "naturaleza": caja.naturaleza,
            "cuenta_padre": caja.cuenta_padre_id,
        }

        for campo, valor in (
            ("codigo", "1.1.1.99"),
            ("tipo_cuenta", TipoCuentaChoices.PASIVO),
            ("naturaleza", NaturalezaCuentaChoices.ACREEDORA),
            ("acepta_movimientos", False),
        ):
            with self.subTest(campo=campo):
                payload = dict(base, **{campo: valor})
                resp = self.client.post(
                    url_editar,
                    data=json.dumps(payload),
                    content_type="application/json",
                )
                self.assertEqual(resp.status_code, 400)
                self.assertIn(campo, resp.json()["errores"])

        payload_nombre = dict(base, nombre="CAJA MONEDA NACIONAL PRINCIPAL")
        resp_ok = self.client.post(
            url_editar,
            data=json.dumps(payload_nombre),
            content_type="application/json",
        )
        self.assertEqual(resp_ok.status_code, 200)
        caja.refresh_from_db()
        self.assertEqual(caja.nombre, "CAJA MONEDA NACIONAL PRINCIPAL")
