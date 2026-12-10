import json
import secrets

from django.contrib.auth import get_user_model
from django.test import RequestFactory, TestCase
from django.urls import reverse

from core.datatables import respuesta_datatable

Usuario = get_user_model()


class AutenticacionYDashboardTests(TestCase):
    def setUp(self):
        self.password = secrets.token_urlsafe(16)
        self.usuario = Usuario.objects.create_user(
            username="contador_prueba",
            email="contador@contable.local",
            password=self.password,
            rol=Usuario.Rol.CONTADOR,
        )

    def test_dashboard_requiere_sesion(self):
        respuesta = self.client.get(reverse("dashboard"))
        self.assertEqual(respuesta.status_code, 302)
        self.assertRedirects(respuesta, f"{reverse('login')}?next={reverse('dashboard')}")

    def test_dashboard_con_sesion(self):
        autenticado = self.client.login(username=self.usuario.username, password=self.password)
        self.assertTrue(autenticado)

        respuesta = self.client.get(reverse("dashboard"))
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "Contable")
        self.assertContains(respuesta, "Punto de venta")
        self.assertNotContains(respuesta, "Usuarios y permisos")

    def test_menu_filtra_modulos_para_rol_consulta(self):
        consulta = Usuario.objects.create_user(username="consulta_prueba", rol=Usuario.Rol.CONSULTA)
        self.client.force_login(consulta)

        respuesta = self.client.get(reverse("dashboard"))

        self.assertContains(respuesta, "Dashboard")
        self.assertContains(respuesta, "Contabilidad")
        self.assertContains(respuesta, "Reportes")
        self.assertContains(respuesta, "Balance general")
        self.assertNotContains(respuesta, "Punto de venta")
        self.assertNotContains(respuesta, "Usuarios y permisos")

    def test_menu_completo_para_superusuario(self):
        usuarios = (
            Usuario.objects.create_user(
                username="administrador_prueba",
                password=secrets.token_urlsafe(16),
                rol=Usuario.Rol.ADMIN,
            ),
            Usuario.objects.create_user(
                username="superusuario_prueba",
                password=secrets.token_urlsafe(16),
                rol=Usuario.Rol.CONSULTA,
                is_superuser=True,
            ),
        )

        for usuario in usuarios:
            with self.subTest(usuario=usuario.username):
                self.client.force_login(usuario)
                respuesta = self.client.get(reverse("dashboard"))

                for modulo in (
                    "Empresa y sucursales",
                    "Punto de venta",
                    "Inventarios",
                    "Compras y proveedores",
                    "Ventas y clientes",
                    "Cuentas por cobrar/pagar",
                    "Usuarios y permisos",
                    "Respaldo y seguridad",
                    "Configuración",
                ):
                    with self.subTest(modulo=modulo):
                        self.assertContains(respuesta, modulo)

    def test_logout_post(self):
        self.client.force_login(self.usuario)
        respuesta = self.client.post(reverse("logout"))
        self.assertRedirects(respuesta, reverse("login"))

        respuesta_tras_salir = self.client.get(reverse("dashboard"))
        self.assertEqual(respuesta_tras_salir.status_code, 302)

    def test_cabeceras_seguridad_presentes(self):
        respuesta = self.client.get(reverse("login"))
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta["X-Frame-Options"], "DENY")
        self.assertEqual(respuesta["X-Content-Type-Options"], "nosniff")
        self.assertIn("default-src 'self'", respuesta["Content-Security-Policy"])


class DataTableHelperTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()
        clave = secrets.token_urlsafe(16)
        for indice, nombre in enumerate(["ana", "beto", "carlos", "daniel"], start=1):
            Usuario.objects.create_user(
                username=f"usr_{nombre}",
                email=f"{nombre}@contable.local",
                password=clave,
                first_name=nombre.capitalize(),
                rol=Usuario.Rol.CONSULTA if indice % 2 else Usuario.Rol.CONTADOR,
            )

    def test_respuesta_datatable_claves_busqueda_y_paginacion(self):
        peticion = self.factory.get(
            "/",
            {
                "draw": "2",
                "start": "0",
                "length": "2",
                "search[value]": "usr_",
                "order[0][column]": "0",
                "order[0][dir]": "desc",
            },
        )
        queryset = Usuario.objects.all()
        respuesta = respuesta_datatable(
            peticion,
            queryset,
            columnas=("username", "first_name", "rol"),
            campos_busqueda=("username", "first_name"),
        )
        self.assertEqual(respuesta.status_code, 200)

        payload = json.loads(respuesta.content)
        self.assertEqual(set(payload.keys()), {"draw", "recordsTotal", "recordsFiltered", "data"})
        self.assertEqual(payload["draw"], 2)
        self.assertEqual(payload["recordsTotal"], 4)
        self.assertEqual(payload["recordsFiltered"], 4)
        self.assertEqual(len(payload["data"]), 2)
        self.assertEqual(payload["data"][0]["username"], "usr_daniel")

    def test_respuesta_datatable_filtro_reduce_filtrados(self):
        peticion = self.factory.get(
            "/",
            {
                "draw": "1",
                "start": "0",
                "length": "10",
                "search[value]": "carlos",
            },
        )
        respuesta = respuesta_datatable(
            peticion,
            Usuario.objects.all(),
            columnas=("username", "first_name"),
            campos_busqueda=("username", "first_name"),
        )
        payload = json.loads(respuesta.content)
        self.assertEqual(payload["recordsTotal"], 4)
        self.assertEqual(payload["recordsFiltered"], 1)
        self.assertEqual(payload["data"][0]["username"], "usr_carlos")
