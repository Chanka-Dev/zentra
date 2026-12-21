import json
import secrets

from django.contrib.auth import get_user_model
from django.template.loader import render_to_string
from django.test import RequestFactory, SimpleTestCase, TestCase, override_settings
from django.urls import reverse

from core.datatables import respuesta_datatable
from core.models import InformacionEmpresa
from cuentas.models import PlanCuenta, TipoCuentaChoices

Usuario = get_user_model()


class DataTableTemplateTests(SimpleTestCase):
    def test_componente_tarjeta_y_cabecera_fija_opcional(self):
        contexto = {
            "tabla_id": "tabla-demo",
            "encabezados": ("Fecha", "Importe"),
            "titulo_tarjeta": "Libro mayor",
            "etiqueta_derecha": "Activo",
            "nota_pie": "Saldo al cierre del periodo.",
        }
        html = render_to_string("components/datatable.html", contexto)

        self.assertIn("table-sticky", html)
        self.assertNotIn("table-striped", html)
        self.assertIn("Libro mayor", html)
        self.assertIn("Activo", html)
        self.assertIn("Saldo al cierre del periodo.", html)

        html_sin_cabecera_fija = render_to_string(
            "components/datatable.html",
            {**contexto, "cabecera_fija": False},
        )
        self.assertNotIn("table-sticky", html_sin_cabecera_fija)


class AutenticacionYDashboardTests(TestCase):
    def setUp(self):
        self.password = secrets.token_urlsafe(16)
        self.usuario = Usuario.objects.create_user(
            username="contador_prueba",
            email="contador@contable.local",
            password=self.password,
            rol=Usuario.Rol.CONTADOR,
        )

    def crear_cuenta(
        self,
        codigo,
        tipo_cuenta,
        *,
        activa=True,
        acepta_movimientos=True,
    ):
        naturaleza = (
            "acreedora"
            if tipo_cuenta
            in (
                TipoCuentaChoices.PASIVO,
                TipoCuentaChoices.PATRIMONIO,
                TipoCuentaChoices.INGRESO,
            )
            else "deudora"
        )
        return PlanCuenta.objects.create(
            codigo=codigo,
            nombre=f"Cuenta {codigo}",
            tipo_cuenta=tipo_cuenta,
            subtipo="detalle",
            nivel=4,
            acepta_movimientos=acepta_movimientos,
            activa=activa,
            naturaleza=naturaleza,
        )

    def test_dashboard_requiere_sesion(self):
        respuesta = self.client.get(reverse("dashboard"))
        self.assertEqual(respuesta.status_code, 302)
        self.assertRedirects(respuesta, f"{reverse('login')}?next={reverse('dashboard')}")

    def test_dashboard_muestra_kpis_y_distribucion_de_cuentas(self):
        PlanCuenta.objects.all().delete()
        self.crear_cuenta("1", TipoCuentaChoices.ACTIVO)
        self.crear_cuenta(
            "2",
            TipoCuentaChoices.ACTIVO,
            acepta_movimientos=False,
        )
        self.crear_cuenta("3", TipoCuentaChoices.INGRESO)
        self.crear_cuenta("4", TipoCuentaChoices.PASIVO, activa=False)
        Usuario.objects.create_user(username="usuario_inactivo", is_active=False)
        self.client.force_login(self.usuario)

        respuesta = self.client.get(reverse("dashboard"))

        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(
            respuesta.context["kpis"],
            {
                "cuentas_activas": 3,
                "cuentas_activas_con_movimientos": 2,
                "cuentas_inactivas": 1,
                "usuarios_activos": 1,
            },
        )
        self.assertEqual(
            respuesta.context["grafico_cuentas"],
            {
                "labels": ["Activo", "Pasivo", "Patrimonio", "Ingreso", "Gasto"],
                "data": [2, 0, 0, 1, 0],
            },
        )

    def test_dashboard_responde_sin_cuentas_activas(self):
        PlanCuenta.objects.all().delete()
        self.crear_cuenta("1", TipoCuentaChoices.ACTIVO, activa=False)
        self.client.force_login(self.usuario)

        respuesta = self.client.get(reverse("dashboard"))

        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.context["kpis"]["cuentas_activas"], 0)
        self.assertEqual(respuesta.context["grafico_cuentas"]["data"], [0, 0, 0, 0, 0])
        self.assertContains(respuesta, "No hay cuentas activas para mostrar en el gráfico.")
        self.assertNotContains(respuesta, 'id="grafico-cuentas"')

    def test_dashboard_con_sesion(self):
        autenticado = self.client.login(username=self.usuario.username, password=self.password)
        self.assertTrue(autenticado)

        respuesta = self.client.get(reverse("dashboard"))
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "Contable")
        self.assertContains(respuesta, "Operaciones")
        self.assertContains(respuesta, "Punto de venta (POS)")
        self.assertContains(respuesta, "Cartera")
        self.assertContains(respuesta, "Cuentas por cobrar/pagar")
        self.assertNotContains(respuesta, "Usuarios y permisos")

    def test_menu_filtra_modulos_para_rol_consulta(self):
        consulta = Usuario.objects.create_user(username="consulta_prueba", rol=Usuario.Rol.CONSULTA)
        self.client.force_login(consulta)

        respuesta = self.client.get(reverse("dashboard"))

        self.assertContains(respuesta, "Dashboard")
        self.assertContains(respuesta, "Operaciones")
        self.assertContains(respuesta, "Punto de venta (POS)")
        self.assertContains(respuesta, "Contabilidad")
        self.assertContains(respuesta, "Reportes")
        self.assertContains(respuesta, "Balance general")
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
                    "Dashboard",
                    "Empresa",
                    "Operaciones",
                    "Punto de venta (POS)",
                    "Compras",
                    "Inventario y Kardex",
                    "Cartera",
                    "Clientes y proveedores",
                    "Cuentas por cobrar/pagar",
                    "Contabilidad",
                    "Plan de cuentas",
                    "Comprobantes",
                    "Libro diario",
                    "Libro mayor",
                    "Reportes",
                    "Usuarios y permisos",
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

    def test_respuesta_datatable_busqueda_por_columna(self):
        peticion = self.factory.get(
            "/",
            {
                "draw": "1",
                "start": "1",
                "length": "1",
                "columns[1][search][value]": "a",
                "order[0][column]": "0",
                "order[0][dir]": "asc",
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
        self.assertEqual(payload["recordsFiltered"], 3)
        self.assertEqual(len(payload["data"]), 1)
        self.assertEqual(payload["data"][0]["username"], "usr_carlos")

    def test_respuesta_datatable_filtros_get_mapeados(self):
        peticion = self.factory.get(
            "/",
            {
                "draw": "1",
                "start": "1",
                "length": "1",
                "rol": Usuario.Rol.CONSULTA,
                "order[0][column]": "0",
                "order[0][dir]": "asc",
            },
        )
        respuesta = respuesta_datatable(
            peticion,
            Usuario.objects.all(),
            columnas=("username", "rol"),
            filtros={"rol": "rol"},
        )
        payload = json.loads(respuesta.content)

        self.assertEqual(payload["recordsTotal"], 4)
        self.assertEqual(payload["recordsFiltered"], 2)
        self.assertEqual(len(payload["data"]), 1)
        self.assertEqual(payload["data"][0]["username"], "usr_carlos")

    def test_respuesta_datatable_calcula_totales_filtrados_antes_de_paginar(self):
        peticion = self.factory.get(
            "/",
            {
                "draw": "1",
                "start": "1",
                "length": "1",
                "search[value]": "a",
                "order[0][column]": "0",
                "order[0][dir]": "asc",
            },
        )
        respuesta = respuesta_datatable(
            peticion,
            Usuario.objects.all(),
            columnas=("id", "username", "first_name"),
            campos_busqueda=("username", "first_name"),
            totales={"usuarios": "id"},
        )
        payload = json.loads(respuesta.content)

        self.assertEqual(payload["recordsTotal"], 4)
        self.assertEqual(payload["recordsFiltered"], 3)
        self.assertEqual(len(payload["data"]), 1)
        self.assertEqual(payload["data"][0]["username"], "usr_carlos")
        ids_filtrados = Usuario.objects.filter(
            username__in=("usr_ana", "usr_carlos", "usr_daniel")
        ).values_list("id", flat=True)
        self.assertEqual(payload["totales"]["usuarios"], str(sum(ids_filtrados)))
        self.assertNotEqual(payload["totales"]["usuarios"], str(payload["data"][0]["id"]))

    def test_respuesta_datatable_totales_queryset_vacio_es_cero_decimal(self):
        peticion = self.factory.get("/", {"search[value]": "sin-coincidencias"})
        respuesta = respuesta_datatable(
            peticion,
            Usuario.objects.all(),
            columnas=("username",),
            campos_busqueda=("username",),
            totales=("id",),
        )
        payload = json.loads(respuesta.content)

        self.assertEqual(payload["recordsFiltered"], 0)
        self.assertEqual(payload["data"], [])
        self.assertEqual(payload["totales"], {"id": "0.00"})


class UsuariosYRolesTests(TestCase):
    def setUp(self):
        self.clave = f"Zentra_{secrets.token_urlsafe(12)}!9"
        self.admin = Usuario.objects.create_user(
            username="pedro_admin",
            email="pedro@contable.local",
            password=self.clave,
            first_name="Pedro",
            rol=Usuario.Rol.ADMIN,
        )
        self.contador = Usuario.objects.create_user(
            username="fabri_contador",
            email="fabri@contable.local",
            password=self.clave,
            first_name="Fabricio",
            rol=Usuario.Rol.CONTADOR,
        )
        self.consulta = Usuario.objects.create_user(
            username="cris_consulta",
            email="cris@contable.local",
            password=self.clave,
            first_name="Cristian",
            rol=Usuario.Rol.CONSULTA,
        )

    def test_solo_admin_puede_acceder_a_gestion_usuarios(self):
        for usuario in (self.contador, self.consulta):
            self.client.force_login(usuario)
            self.assertEqual(self.client.get(reverse("usuarios_lista")).status_code, 403)
            self.assertEqual(self.client.get(reverse("usuarios_datos")).status_code, 403)
            self.assertEqual(
                self.client.post(
                    reverse("usuarios_crear"),
                    data=json.dumps({}),
                    content_type="application/json",
                ).status_code,
                403,
            )
            self.assertEqual(
                self.client.post(
                    reverse("usuarios_editar", args=[self.consulta.id]),
                    data=json.dumps({}),
                    content_type="application/json",
                ).status_code,
                403,
            )
            self.assertEqual(
                self.client.post(
                    reverse("usuarios_estado", args=[self.consulta.id]),
                    data=json.dumps({}),
                    content_type="application/json",
                ).status_code,
                403,
            )

        self.client.force_login(self.admin)
        self.assertEqual(self.client.get(reverse("usuarios_lista")).status_code, 200)
        resp_datos = self.client.get(reverse("usuarios_datos"), {"draw": "1"})
        self.assertEqual(resp_datos.status_code, 200)
        self.assertEqual(json.loads(resp_datos.content)["recordsTotal"], 3)

    def test_admin_crea_y_rechaza_duplicados_o_clave_debil(self):
        self.client.force_login(self.admin)
        clave_nueva = f"Segura_{secrets.token_urlsafe(10)}!2"
        resp = self.client.post(
            reverse("usuarios_crear"),
            data=json.dumps(
                {
                    "username": "andy_nuevo",
                    "first_name": "Andy",
                    "last_name": "Dev",
                    "email": "andy@contable.local",
                    "rol": Usuario.Rol.CONTADOR,
                    "password": clave_nueva,
                    "password_confirmacion": clave_nueva,
                }
            ),
            content_type="application/json",
        )
        self.assertEqual(resp.status_code, 201)
        payload = json.loads(resp.content)
        self.assertTrue(payload["ok"])
        self.assertEqual(payload["data"]["username"], "andy_nuevo")

        self.client.logout()
        self.assertTrue(self.client.login(username="andy_nuevo", password=clave_nueva))

        self.client.force_login(self.admin)
        resp_dup = self.client.post(
            reverse("usuarios_crear"),
            data=json.dumps(
                {
                    "username": "andy_nuevo",
                    "first_name": "Andy",
                    "last_name": "Dev",
                    "email": "otro@contable.local",
                    "rol": Usuario.Rol.CONSULTA,
                    "password": "123",
                    "password_confirmacion": "123",
                }
            ),
            content_type="application/json",
        )
        self.assertEqual(resp_dup.status_code, 400)
        errores = json.loads(resp_dup.content)["errores"]
        self.assertIn("username", errores)
        self.assertIn("password", errores)

    def test_admin_edita_y_alterna_estado_con_protecciones_propias(self):
        self.client.force_login(self.admin)

        resp_edit = self.client.post(
            reverse("usuarios_editar", args=[self.consulta.id]),
            data=json.dumps(
                {
                    "first_name": "Cristian Editado",
                    "last_name": "QA",
                    "email": "cris.qa@contable.local",
                    "rol": Usuario.Rol.CONTADOR,
                }
            ),
            content_type="application/json",
        )
        self.assertEqual(resp_edit.status_code, 200)
        self.consulta.refresh_from_db()
        self.assertEqual(self.consulta.rol, Usuario.Rol.CONTADOR)
        self.assertEqual(self.consulta.email, "cris.qa@contable.local")

        resp_self_role = self.client.post(
            reverse("usuarios_editar", args=[self.admin.id]),
            data=json.dumps(
                {
                    "first_name": "Pedro",
                    "last_name": "",
                    "email": "pedro@contable.local",
                    "rol": Usuario.Rol.CONSULTA,
                }
            ),
            content_type="application/json",
        )
        self.assertEqual(resp_self_role.status_code, 400)

        resp_self_estado = self.client.post(
            reverse("usuarios_estado", args=[self.admin.id]),
            data=json.dumps({}),
            content_type="application/json",
        )
        self.assertEqual(resp_self_estado.status_code, 400)

        resp_estado = self.client.post(
            reverse("usuarios_estado", args=[self.consulta.id]),
            data=json.dumps({}),
            content_type="application/json",
        )
        self.assertEqual(resp_estado.status_code, 200)
        self.consulta.refresh_from_db()
        self.assertFalse(self.consulta.is_active)

        self.client.logout()
        self.assertFalse(self.client.login(username=self.consulta.username, password=self.clave))


class InformacionEmpresaTests(TestCase):
    def setUp(self):
        self.clave = f"Zentra_{secrets.token_urlsafe(12)}!9"
        self.admin = Usuario.objects.create_user(
            username="empresa_admin",
            password=self.clave,
            rol=Usuario.Rol.ADMIN,
        )
        self.contador = Usuario.objects.create_user(
            username="empresa_contador",
            password=self.clave,
            rol=Usuario.Rol.CONTADOR,
        )
        self.consulta = Usuario.objects.create_user(
            username="empresa_consulta",
            password=self.clave,
            rol=Usuario.Rol.CONSULTA,
        )
        self.datos = {
            "razon_social": "Comercial La Canasta S.R.L.",
            "nombre_comercial": "La Canasta",
            "tipo_sociedad": "Sociedad de Responsabilidad Limitada",
            "nit": "1029384756",
            "actividad_economica": "Venta minorista de alimentos",
            "direccion": "Av. Principal 123, Santa Cruz",
            "telefono": "+591 3 123-4567",
            "correo": "contacto@canasta.example",
            "representante_legal": "Representante de prueba",
        }

    def guardar_empresa(self, datos):
        return self.client.post(
            reverse("empresa_guardar"),
            data=json.dumps(datos),
            content_type="application/json",
        )

    def test_admin_crea_actualiza_y_consulta_datos_de_empresa(self):
        self.client.force_login(self.admin)

        respuesta_vacia = self.client.get(reverse("empresa_datos"))
        self.assertEqual(respuesta_vacia.status_code, 200)
        self.assertEqual(json.loads(respuesta_vacia.content)["data"], {})

        creada = self.guardar_empresa(self.datos)
        self.assertEqual(creada.status_code, 201)
        self.assertEqual(json.loads(creada.content)["data"]["nit"], self.datos["nit"])
        self.assertEqual(InformacionEmpresa.objects.count(), 1)
        self.assertEqual(InformacionEmpresa.objects.get().pk, 1)

        actualizada = self.guardar_empresa(
            {**self.datos, "nombre_comercial": "La Canasta Actualizada"}
        )
        self.assertEqual(actualizada.status_code, 200)
        self.assertEqual(
            json.loads(actualizada.content)["data"]["nombre_comercial"],
            "La Canasta Actualizada",
        )
        self.assertEqual(InformacionEmpresa.objects.count(), 1)

        self.client.force_login(self.contador)
        respuesta_pagina = self.client.get(reverse("empresa_info"))
        self.assertEqual(respuesta_pagina.status_code, 200)
        self.assertContains(respuesta_pagina, "Información de la empresa")
        respuesta_datos = self.client.get(reverse("empresa_datos"))
        self.assertEqual(respuesta_datos.status_code, 200)

    def test_endpoint_rechaza_json_invalido_y_datos_invalidos(self):
        self.client.force_login(self.admin)

        json_invalido = self.client.post(
            reverse("empresa_guardar"),
            data="{",
            content_type="application/json",
        )
        self.assertEqual(json_invalido.status_code, 400)

        datos_invalidos = self.guardar_empresa({**self.datos, "correo": "correo-invalido"})
        self.assertEqual(datos_invalidos.status_code, 400)
        errores = json.loads(datos_invalidos.content)["errores"]
        self.assertIn("correo", errores)
        self.assertFalse(InformacionEmpresa.objects.exists())

    def test_solo_admin_y_contador_pueden_acceder(self):
        self.client.force_login(self.consulta)

        self.assertEqual(self.client.get(reverse("empresa_info")).status_code, 403)
        self.assertEqual(self.client.get(reverse("empresa_datos")).status_code, 403)
        self.assertEqual(self.guardar_empresa(self.datos).status_code, 403)

        self.client.logout()
        self.assertEqual(self.client.get(reverse("empresa_datos")).status_code, 401)
        self.assertEqual(self.client.get(reverse("empresa_info")).status_code, 302)


class SubrutaDespliegueTests(TestCase):
    def test_usuarios_template_expone_plantillas_url_con_subruta(self):
        from django.urls import get_script_prefix, set_script_prefix

        clave = f"Zentra_{secrets.token_urlsafe(12)}!9"
        admin = Usuario.objects.create_user(
            username="subruta_admin",
            password=clave,
            rol=Usuario.Rol.ADMIN,
        )
        self.client.force_login(admin)

        url_lista = reverse("usuarios_lista")
        prefijo_anterior = get_script_prefix()
        set_script_prefix("/contable/")
        self.addCleanup(set_script_prefix, prefijo_anterior)

        respuesta = self.client.get(url_lista)

        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, 'data-url-editar-plantilla="/contable/usuarios/0/editar/"')
        self.assertContains(respuesta, 'data-url-estado-plantilla="/contable/usuarios/0/estado/"')

    def test_middleware_csp_respeta_path_info_en_admin_con_script_name(self):
        from django.http import HttpResponse

        from core.middleware import SecurityHeadersMiddleware

        middleware = SecurityHeadersMiddleware(lambda req: HttpResponse("ok"))
        request_admin = RequestFactory().get("/contable/admin/")
        request_admin.path_info = "/admin/"
        resp_admin = middleware(request_admin)
        self.assertNotIn("Content-Security-Policy", resp_admin)

        request_app = RequestFactory().get("/contable/cuentas/")
        request_app.path_info = "/cuentas/"
        resp_app = middleware(request_app)
        self.assertIn("Content-Security-Policy", resp_app)


class PaginasPublicasTests(TestCase):
    """Login, 404 y 500 (C-05): render, mensajes y compatibilidad con la CSP."""

    def setUp(self):
        self.usuario = get_user_model().objects.create_user(
            username="ceci", password="Clave-segura-123"
        )

    def _sin_recursos_externos(self, html):
        self.assertNotIn("onclick=", html)
        self.assertNotIn(" style=", html)
        self.assertNotIn("https://", html)
        self.assertNotIn("http://", html)

    def test_login_renderiza_y_cumple_csp(self):
        resp = self.client.get(reverse("login"))
        self.assertEqual(resp.status_code, 200)
        html = resp.content.decode()
        self.assertIn('id="form-login"', html)
        self.assertIn('id="error-username"', html)
        self.assertIn('id="error-password"', html)
        self._sin_recursos_externos(html)

    def test_login_incorrecto_muestra_alerta(self):
        resp = self.client.post(reverse("login"), {"username": "ceci", "password": "mala"})
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "El usuario o la contraseña son incorrectos")
        self.assertContains(resp, "is-invalid")
        self.assertNotContains(resp, "mala")

    def test_login_correcto_redirige(self):
        resp = self.client.post(
            reverse("login"), {"username": "ceci", "password": "Clave-segura-123"}
        )
        self.assertRedirects(resp, reverse("dashboard"), fetch_redirect_response=False)

    def test_404_personalizado(self):
        resp = self.client.get("/no-existe-xyz/")
        self.assertEqual(resp.status_code, 404)
        html = resp.content.decode()
        self.assertIn("Página no encontrada", html)
        self.assertIn("data-history-back", html)
        self._sin_recursos_externos(html)

    def test_500_personalizado(self):
        from django.test import RequestFactory

        from .views import server_error

        resp = server_error(RequestFactory().get("/falla/"))
        self.assertEqual(resp.status_code, 500)
        html = resp.content.decode()
        self.assertIn("Algo salió mal", html)
        self.assertIn("data-reload", html)
        self._sin_recursos_externos(html)


@override_settings(DEBUG=True)
class PaginasErrorEnDebugTests(TestCase):
    def test_404_propio_con_debug(self):
        resp = self.client.get("/ruta-que-no-existe/")
        self.assertEqual(resp.status_code, 404)
        self.assertContains(resp, "Página no encontrada", status_code=404)
        self.assertNotContains(resp, "Django tried these URL patterns", status_code=404)


class ErroresConSubrutaTests(TestCase):
    def test_enlaces_de_404_y_500_respetan_subruta(self):
        from django.test import RequestFactory
        from django.urls import get_script_prefix, set_script_prefix

        from core.views import server_error

        anterior = get_script_prefix()
        set_script_prefix("/contable/")
        self.addCleanup(set_script_prefix, anterior)
        html = server_error(RequestFactory().get("/x/")).content.decode()
        self.assertIn('href="/contable/"', html)
        self.assertNotIn('href="/"', html)


class IntegracionGeneralPermisosTests(TestCase):
    """P-14: navegación del menú lateral, URLs integradas y control de permisos por rol."""

    def setUp(self):
        clave = f"Zentra_{secrets.token_urlsafe(12)}!9"
        self.admin = Usuario.objects.create_user(
            username="p14_admin",
            password=clave,
            rol=Usuario.Rol.ADMIN,
        )
        self.contador = Usuario.objects.create_user(
            username="p14_contador",
            password=clave,
            rol=Usuario.Rol.CONTADOR,
        )
        self.consulta = Usuario.objects.create_user(
            username="p14_consulta",
            password=clave,
            rol=Usuario.Rol.CONSULTA,
        )

    def test_menu_lateral_expone_enlaces_y_permisos_por_rol(self):
        self.client.force_login(self.admin)
        resp_admin = self.client.get(reverse("dashboard"))
        self.assertEqual(resp_admin.status_code, 200)
        for url_name in (
            "dashboard",
            "empresa_info",
            "usuarios_lista",
            "operaciones:pos",
            "operaciones:compras",
            "operaciones:inventario",
            "cartera:terceros",
            "cartera:cuentas",
            "cuentas:plan_cuentas",
            "comprobantes:lista",
            "libros:diario",
            "libros:mayor",
        ):
            self.assertContains(resp_admin, reverse(url_name))

        self.client.force_login(self.consulta)
        resp_consulta = self.client.get(reverse("dashboard"))
        self.assertEqual(resp_consulta.status_code, 200)
        self.assertNotContains(resp_consulta, reverse("empresa_info"))
        self.assertNotContains(resp_consulta, reverse("usuarios_lista"))
        for url_name in (
            "operaciones:pos",
            "operaciones:compras",
            "operaciones:inventario",
            "cartera:terceros",
            "cartera:cuentas",
            "cuentas:plan_cuentas",
            "comprobantes:lista",
            "libros:diario",
            "libros:mayor",
        ):
            self.assertContains(resp_consulta, reverse(url_name))

    def test_rutas_integradas_respetan_roles(self):
        rutas_html_lectura = (
            "dashboard",
            "operaciones:pos",
            "operaciones:compras",
            "operaciones:inventario",
            "cartera:terceros",
            "cartera:cuentas",
            "cuentas:plan_cuentas",
            "comprobantes:lista",
            "libros:diario",
            "libros:mayor",
        )
        self.client.logout()
        for url_name in rutas_html_lectura + ("empresa_info", "usuarios_lista"):
            self.assertEqual(self.client.get(reverse(url_name)).status_code, 302)

        self.client.force_login(self.consulta)
        for url_name in rutas_html_lectura:
            self.assertEqual(self.client.get(reverse(url_name)).status_code, 200)
        self.assertEqual(self.client.get(reverse("empresa_info")).status_code, 403)
        self.assertEqual(self.client.get(reverse("usuarios_lista")).status_code, 403)

        self.client.force_login(self.contador)
        self.assertEqual(self.client.get(reverse("empresa_info")).status_code, 200)
        self.assertEqual(self.client.get(reverse("usuarios_lista")).status_code, 403)

        self.client.force_login(self.admin)
        self.assertEqual(self.client.get(reverse("usuarios_lista")).status_code, 200)

    def test_submenu_contabilidad_se_abre_en_libros(self):
        self.client.force_login(self.contador)
        resp = self.client.get(reverse("libros:diario"))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'id="contabilidadSubmenu"')
        self.assertContains(resp, 'class="collapse app-submenu show"')

    def test_submenu_operaciones_se_abre_en_pos(self):
        self.client.force_login(self.contador)
        resp = self.client.get(reverse("operaciones:pos"))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'id="operacionesSubmenu"')
        self.assertContains(resp, 'class="collapse app-submenu show"')

    def test_dashboard_cumple_csp_y_boton_cerrar_menu_apunta_al_sidebar(self):
        PlanCuenta.objects.get_or_create(
            codigo="9.9.9.01",
            defaults={
                "nombre": "Cuenta CSP Test",
                "tipo_cuenta": TipoCuentaChoices.ACTIVO,
                "subtipo": "detalle",
                "nivel": 4,
                "acepta_movimientos": True,
                "activa": True,
                "naturaleza": "deudora",
            },
        )
        self.client.force_login(self.contador)
        resp = self.client.get(reverse("dashboard"))
        self.assertEqual(resp.status_code, 200)
        html = resp.content.decode()
        self.assertIn('class="dashboard-chart-wrap"', html)
        self.assertNotIn(" style=", html)
        self.assertIn('data-bs-dismiss="offcanvas"', html)
        self.assertIn('data-bs-target="#contableSidebar"', html)
