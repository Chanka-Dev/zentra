import json
import secrets

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import PlanCuenta

Usuario = get_user_model()


class PlanCuentaApiTests(TestCase):
    def setUp(self):
        self.admin = Usuario.objects.create_user(
            username="admin_plan",
            password=secrets.token_urlsafe(16),
            rol=Usuario.Rol.ADMIN,
        )
        self.client.force_login(self.admin)
        self.padre = PlanCuenta.objects.get(codigo="1.1.1")

    @staticmethod
    def payload(**overrides):
        datos = {
            "codigo": "1.1.1.98",
            "nombre": "CUENTA API PRUEBA",
            "tipo_cuenta": "activo",
            "subtipo": "detalle",
            "nivel": 4,
            "acepta_movimientos": True,
            "naturaleza": "deudora",
            "cuenta_padre": PlanCuenta.objects.get(codigo="1.1.1").pk,
        }
        return {**datos, **overrides}

    def test_crea_cuenta_con_padre_y_devuelve_json(self):
        respuesta = self.client.post(
            reverse("cuentas:plan_cuenta_crear"),
            data=json.dumps(self.payload()),
            content_type="application/json",
        )

        self.assertEqual(respuesta.status_code, 201)
        cuenta = PlanCuenta.objects.get(codigo="1.1.1.98")
        self.assertEqual(cuenta.cuenta_padre, self.padre)
        self.assertEqual(respuesta.json()["data"]["cuenta_padre_codigo"], "1.1.1")

    def test_detalle_y_actualizacion_de_cuenta(self):
        hija = PlanCuenta.objects.create(
            codigo="1.1.1.98",
            nombre="CUENTA API PRUEBA",
            tipo_cuenta="activo",
            subtipo="detalle",
            nivel=4,
            acepta_movimientos=True,
            naturaleza="deudora",
            cuenta_padre=self.padre,
        )
        respuesta_detalle = self.client.get(
            reverse("cuentas:plan_cuenta_detalle", args=(hija.pk,))
        )
        self.assertEqual(respuesta_detalle.status_code, 200)
        self.assertEqual(respuesta_detalle.json()["data"]["codigo"], hija.codigo)

        respuesta_edicion = self.client.post(
            reverse("cuentas:plan_cuenta_editar", args=(hija.pk,)),
            data=json.dumps(self.payload(nombre="NOMBRE ACTUALIZADO")),
            content_type="application/json",
        )
        self.assertEqual(respuesta_edicion.status_code, 200)
        hija.refresh_from_db()
        self.assertEqual(hija.nombre, "NOMBRE ACTUALIZADO")

    def test_rechaza_codigo_cuyo_padre_no_coincide(self):
        respuesta = self.client.post(
            reverse("cuentas:plan_cuenta_crear"),
            data=json.dumps(self.payload(codigo="1.1.2.98")),
            content_type="application/json",
        )

        self.assertEqual(respuesta.status_code, 400)
        self.assertIn("cuenta_padre", respuesta.json()["errores"])

    def test_busqueda_ajax_filtra_por_codigo_o_nombre(self):
        PlanCuenta.objects.create(
            **{
                key: value
                for key, value in self.payload().items()
                if key != "cuenta_padre"
            },
            cuenta_padre=self.padre,
        )

        respuesta = self.client.get(
            reverse("cuentas:plan_cuentas_datos"),
            {"draw": "1", "start": "0", "length": "10", "search[value]": "CUENTA API PRUEBA"},
        )

        self.assertEqual(respuesta.status_code, 200)
        payload = respuesta.json()
        self.assertEqual(payload["recordsFiltered"], 1)
        self.assertEqual(payload["data"][0]["codigo"], "1.1.1.98")

    def test_estado_desactiva_sin_borrar_y_rechaza_padre_con_hijos_activos(self):
        hija = PlanCuenta.objects.create(
            **{
                key: value
                for key, value in self.payload().items()
                if key != "cuenta_padre"
            },
            cuenta_padre=self.padre,
        )

        respuesta_padre = self.client.post(
            reverse("cuentas:plan_cuenta_estado", args=(self.padre.pk,))
        )
        self.assertEqual(respuesta_padre.status_code, 409)

        respuesta_hija = self.client.post(
            reverse("cuentas:plan_cuenta_estado", args=(hija.pk,))
        )
        self.assertEqual(respuesta_hija.status_code, 200)
        hija.refresh_from_db()
        self.assertFalse(hija.activa)
        self.assertTrue(PlanCuenta.objects.filter(pk=hija.pk).exists())

    def test_usuario_solo_consulta_no_puede_crear_cuentas(self):
        consulta = Usuario.objects.create_user(
            username="consulta_plan",
            password=secrets.token_urlsafe(16),
            rol=Usuario.Rol.CONSULTA,
        )
        self.client.force_login(consulta)

        respuesta = self.client.post(
            reverse("cuentas:plan_cuenta_crear"),
            data=json.dumps(self.payload()),
            content_type="application/json",
        )

        self.assertEqual(respuesta.status_code, 403)
        self.assertFalse(PlanCuenta.objects.filter(codigo="1.1.1.98").exists())
