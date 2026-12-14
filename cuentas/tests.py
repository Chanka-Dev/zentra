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
