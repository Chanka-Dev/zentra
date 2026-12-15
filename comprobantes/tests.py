import json
import secrets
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


class ComprobantesBaseTestCase(TestCase):
    """Base de pruebas con usuarios por rol y cuentas de prueba aisladas."""

    def setUp(self):
        self.contador = Usuario.objects.create_user(
            username="contador_comp",
            password=secrets.token_urlsafe(16),
            rol=Usuario.Rol.CONTADOR,
        )
        self.admin = Usuario.objects.create_user(
            username="admin_comp",
            password=secrets.token_urlsafe(16),
            rol=Usuario.Rol.ADMIN,
        )
        self.consulta = Usuario.objects.create_user(
            username="consulta_comp",
            password=secrets.token_urlsafe(16),
            rol=Usuario.Rol.CONSULTA,
        )

        self.cuenta_caja = PlanCuenta.objects.create(
            codigo="9.1.01",
            nombre="Caja General Prueba",
            tipo_cuenta=TipoCuentaChoices.ACTIVO,
            subtipo="detalle",
            nivel=3,
            acepta_movimientos=True,
            activa=True,
            naturaleza=NaturalezaCuentaChoices.DEUDORA,
        )
        self.cuenta_banco = PlanCuenta.objects.create(
            codigo="9.1.02",
            nombre="Banco Nacional Prueba",
            tipo_cuenta=TipoCuentaChoices.ACTIVO,
            subtipo="detalle",
            nivel=3,
            acepta_movimientos=True,
            activa=True,
            naturaleza=NaturalezaCuentaChoices.DEUDORA,
        )
        self.cuenta_ingresos = PlanCuenta.objects.create(
            codigo="9.4.01",
            nombre="Ventas de Servicios Prueba",
            tipo_cuenta=TipoCuentaChoices.INGRESO,
            subtipo="detalle",
            nivel=3,
            acepta_movimientos=True,
            activa=True,
            naturaleza=NaturalezaCuentaChoices.ACREEDORA,
        )
        self.cuenta_gastos = PlanCuenta.objects.create(
            codigo="9.5.01",
            nombre="Gastos Administrativos Prueba",
            tipo_cuenta=TipoCuentaChoices.GASTO,
            subtipo="detalle",
            nivel=3,
            acepta_movimientos=True,
            activa=True,
            naturaleza=NaturalezaCuentaChoices.DEUDORA,
        )
        self.cuenta_agrupadora = PlanCuenta.objects.create(
            codigo="9.1",
            nombre="Activo Corriente Agrupadora Prueba",
            tipo_cuenta=TipoCuentaChoices.ACTIVO,
            subtipo="grupo",
            nivel=2,
            acepta_movimientos=False,
            activa=True,
            naturaleza=NaturalezaCuentaChoices.DEUDORA,
        )
        self.cuenta_inactiva = PlanCuenta.objects.create(
            codigo="9.9.99",
            nombre="Cuenta Inactiva Prueba",
            tipo_cuenta=TipoCuentaChoices.GASTO,
            subtipo="detalle",
            nivel=3,
            acepta_movimientos=True,
            activa=False,
            naturaleza=NaturalezaCuentaChoices.DEUDORA,
        )

    def _payload_valido(self, **extra):
        datos = {
            "tipo": TipoComprobanteChoices.INGRESO,
            "fecha": "2026-12-13",
            "concepto": "Cobro por servicios de consultoría",
            "referencia": "FAC-001",
            "confirmar": False,
            "lineas": [
                {
                    "cuenta_id": self.cuenta_caja.id,
                    "descripcion": "Ingreso a caja",
                    "debe": "1250.55",
                    "haber": "0.00",
                },
                {
                    "cuenta_id": self.cuenta_ingresos.id,
                    "descripcion": "Ingreso devengado",
                    "debe": "0.00",
                    "haber": "1250.55",
                },
            ],
        }
        datos.update(extra)
        return datos

    def _post_json(self, url, payload):
        return self.client.post(
            url,
            data=json.dumps(payload),
            content_type="application/json",
        )


class ComprobantesCreacionYCuadreTests(ComprobantesBaseTestCase):
    def test_crea_comprobante_cuadrado_en_borrador_y_precision_decimal(self):
        self.client.force_login(self.contador)
        respuesta = self._post_json(
            reverse("comprobantes:crear_json"),
            self._payload_valido(
                lineas=[
                    {"cuenta_id": self.cuenta_caja.id, "debe": "100.10", "haber": "0.00"},
                    {"cuenta_id": self.cuenta_banco.id, "debe": "200.20", "haber": "0.00"},
                    {"cuenta_id": self.cuenta_ingresos.id, "debe": "0.00", "haber": "300.30"},
                ]
            ),
        )

        self.assertEqual(respuesta.status_code, 201)
        cuerpo = respuesta.json()
        self.assertTrue(cuerpo["ok"])
        self.assertEqual(cuerpo["data"]["numero"], "ING-2026-00001")
        self.assertEqual(cuerpo["data"]["estado"], EstadoComprobanteChoices.BORRADOR)
        self.assertEqual(cuerpo["data"]["total_debe"], "300.30")
        self.assertEqual(cuerpo["data"]["total_haber"], "300.30")
        self.assertEqual(len(cuerpo["data"]["lineas"]), 3)

        comprobante = Comprobante.objects.get(pk=cuerpo["data"]["id"])
        self.assertEqual(comprobante.total_debe, Decimal("300.30"))
        self.assertEqual(comprobante.total_haber, Decimal("300.30"))
        self.assertTrue(comprobante.esta_cuadrado)
        self.assertEqual(comprobante.diferencia, Decimal("0.00"))
        self.assertEqual(comprobante.lineas.count(), 3)

    def test_crea_y_confirma_inmediatamente_si_confirmar_es_true(self):
        self.client.force_login(self.admin)
        respuesta = self._post_json(
            reverse("comprobantes:crear_json"),
            self._payload_valido(confirmar=True),
        )

        self.assertEqual(respuesta.status_code, 201)
        data = respuesta.json()["data"]
        self.assertEqual(data["estado"], EstadoComprobanteChoices.CONFIRMADO)
        self.assertEqual(data["confirmado_por"], self.admin.username)
        self.assertIsNotNone(data["fecha_confirmacion"])

    def test_rechaza_comprobante_descuadrado_y_no_persiste_nada(self):
        self.client.force_login(self.contador)
        payload = self._payload_valido(
            confirmar=True,
            lineas=[
                {"cuenta_id": self.cuenta_caja.id, "debe": "500.00", "haber": "0.00"},
                {"cuenta_id": self.cuenta_ingresos.id, "debe": "0.00", "haber": "499.99"},
            ],
        )

        respuesta = self._post_json(reverse("comprobantes:crear_json"), payload)

        self.assertEqual(respuesta.status_code, 422)
        cuerpo = respuesta.json()
        self.assertFalse(cuerpo["ok"])
        self.assertIn("cuadre", cuerpo["errores"])
        self.assertEqual(Comprobante.objects.count(), 0)
        self.assertEqual(ComprobanteLinea.objects.count(), 0)

    def test_rechaza_lineas_y_cuentas_invalidas(self):
        self.client.force_login(self.contador)
        casos = [
            (
                "menos_de_dos_lineas",
                [{"cuenta_id": self.cuenta_caja.id, "debe": "100.00", "haber": "0.00"}],
            ),
            (
                "monto_negativo",
                [
                    {"cuenta_id": self.cuenta_caja.id, "debe": "-10.00", "haber": "0.00"},
                    {"cuenta_id": self.cuenta_ingresos.id, "debe": "0.00", "haber": "10.00"},
                ],
            ),
            (
                "mas_de_dos_decimales",
                [
                    {"cuenta_id": self.cuenta_caja.id, "debe": "10.125", "haber": "0.00"},
                    {"cuenta_id": self.cuenta_ingresos.id, "debe": "0.00", "haber": "10.125"},
                ],
            ),
            (
                "debe_y_haber_en_misma_linea",
                [
                    {"cuenta_id": self.cuenta_caja.id, "debe": "50.00", "haber": "10.00"},
                    {"cuenta_id": self.cuenta_ingresos.id, "debe": "0.00", "haber": "40.00"},
                ],
            ),
            (
                "linea_en_cero",
                [
                    {"cuenta_id": self.cuenta_caja.id, "debe": "0.00", "haber": "0.00"},
                    {"cuenta_id": self.cuenta_ingresos.id, "debe": "10.00", "haber": "0.00"},
                ],
            ),
            (
                "cuenta_agrupadora",
                [
                    {"cuenta_id": self.cuenta_agrupadora.id, "debe": "100.00", "haber": "0.00"},
                    {"cuenta_id": self.cuenta_ingresos.id, "debe": "0.00", "haber": "100.00"},
                ],
            ),
            (
                "cuenta_inactiva",
                [
                    {"cuenta_id": self.cuenta_inactiva.id, "debe": "100.00", "haber": "0.00"},
                    {"cuenta_id": self.cuenta_ingresos.id, "debe": "0.00", "haber": "100.00"},
                ],
            ),
        ]

        for nombre, lineas in casos:
            with self.subTest(caso=nombre):
                respuesta = self._post_json(
                    reverse("comprobantes:crear_json"),
                    self._payload_valido(lineas=lineas),
                )
                self.assertEqual(respuesta.status_code, 422)
                self.assertFalse(respuesta.json()["ok"])

        self.assertEqual(Comprobante.objects.count(), 0)

    def test_rechaza_json_malformado_con_400_sin_traza(self):
        self.client.force_login(self.contador)
        respuesta = self.client.post(
            reverse("comprobantes:crear_json"),
            data="{no-es-json",
            content_type="application/json",
        )
        self.assertEqual(respuesta.status_code, 400)
        self.assertFalse(respuesta.json()["ok"])
        self.assertNotIn("Traceback", respuesta.content.decode("utf-8"))


class ComprobantesNumeracionYFlujoEstadoTests(ComprobantesBaseTestCase):
    def test_numeracion_secuencial_por_tipo_y_gestion_sin_reutilizar_anulados(self):
        self.client.force_login(self.contador)
        url_crear = reverse("comprobantes:crear_json")

        r1 = self._post_json(
            url_crear,
            self._payload_valido(tipo=TipoComprobanteChoices.INGRESO, fecha="2026-12-10"),
        )
        r2 = self._post_json(
            url_crear,
            self._payload_valido(tipo=TipoComprobanteChoices.INGRESO, fecha="2026-12-11"),
        )
        r_egr = self._post_json(
            url_crear,
            self._payload_valido(tipo=TipoComprobanteChoices.EGRESO, fecha="2026-12-11"),
        )
        r_2027 = self._post_json(
            url_crear,
            self._payload_valido(tipo=TipoComprobanteChoices.INGRESO, fecha="2027-01-05"),
        )

        self.assertEqual(r1.json()["data"]["numero"], "ING-2026-00001")
        self.assertEqual(r2.json()["data"]["numero"], "ING-2026-00002")
        self.assertEqual(r_egr.json()["data"]["numero"], "EGR-2026-00001")
        self.assertEqual(r_2027.json()["data"]["numero"], "ING-2027-00001")

        # Anular ING-2026-00002 no debe hacer que el siguiente repita 00002.
        comp2_id = r2.json()["data"]["id"]
        r_anu = self._post_json(
            reverse("comprobantes:anular_json", args=[comp2_id]),
            {"motivo": "Error en fecha del respaldo"},
        )
        self.assertEqual(r_anu.status_code, 200)
        self.assertEqual(r_anu.json()["data"]["estado"], EstadoComprobanteChoices.ANULADO)

        r3 = self._post_json(
            url_crear,
            self._payload_valido(tipo=TipoComprobanteChoices.INGRESO, fecha="2026-12-12"),
        )
        self.assertEqual(r3.json()["data"]["numero"], "ING-2026-00003")

    def test_editar_confirmar_y_anular_controlado(self):
        self.client.force_login(self.contador)
        r_crear = self._post_json(
            reverse("comprobantes:crear_json"),
            self._payload_valido(),
        )
        self.assertEqual(r_crear.status_code, 201)
        comp_id = r_crear.json()["data"]["id"]

        # Editar en borrador cambiando monto y tipo -> reasigna número correlativo al nuevo tipo.
        r_edit = self._post_json(
            reverse("comprobantes:editar_json", args=[comp_id]),
            self._payload_valido(
                tipo=TipoComprobanteChoices.TRASPASO,
                concepto="Traspaso ajustado",
                lineas=[
                    {"cuenta_id": self.cuenta_banco.id, "debe": "800.00", "haber": "0.00"},
                    {"cuenta_id": self.cuenta_caja.id, "debe": "0.00", "haber": "800.00"},
                ],
            ),
        )
        self.assertEqual(r_edit.status_code, 200)
        self.assertEqual(r_edit.json()["data"]["numero"], "TRA-2026-00001")
        self.assertEqual(r_edit.json()["data"]["total_debe"], "800.00")

        # Confirmar comprobante.
        r_conf = self.client.post(reverse("comprobantes:confirmar_json", args=[comp_id]))
        self.assertEqual(r_conf.status_code, 200)
        self.assertEqual(r_conf.json()["data"]["estado"], EstadoComprobanteChoices.CONFIRMADO)

        # Ya confirmado no se puede editar ni volver a confirmar.
        r_edit_conf = self._post_json(
            reverse("comprobantes:editar_json", args=[comp_id]),
            self._payload_valido(concepto="Intento ilegal"),
        )
        self.assertEqual(r_edit_conf.status_code, 422)
        self.assertIn("estado", r_edit_conf.json()["errores"])

        r_reconf = self.client.post(reverse("comprobantes:confirmar_json", args=[comp_id]))
        self.assertEqual(r_reconf.status_code, 422)

        # Anulación sin motivo falla con 422.
        r_anu_sin_motivo = self._post_json(
            reverse("comprobantes:anular_json", args=[comp_id]),
            {"motivo": "   "},
        )
        self.assertEqual(r_anu_sin_motivo.status_code, 422)
        self.assertIn("motivo", r_anu_sin_motivo.json()["errores"])

        # Anulación con motivo conserva el registro marcado como anulado.
        r_anu = self._post_json(
            reverse("comprobantes:anular_json", args=[comp_id]),
            {"motivo": "Duplicado con comprobante físico"},
        )
        self.assertEqual(r_anu.status_code, 200)
        data_anu = r_anu.json()["data"]
        self.assertEqual(data_anu["estado"], EstadoComprobanteChoices.ANULADO)
        self.assertEqual(data_anu["motivo_anulacion"], "Duplicado con comprobante físico")
        self.assertEqual(Comprobante.objects.filter(pk=comp_id).count(), 1)

        # No se permite volver a anular ni editar un anulado.
        self.assertEqual(
            self._post_json(
                reverse("comprobantes:anular_json", args=[comp_id]),
                {"motivo": "Otro motivo"},
            ).status_code,
            422,
        )
        self.assertEqual(
            self._post_json(
                reverse("comprobantes:editar_json", args=[comp_id]),
                self._payload_valido(),
            ).status_code,
            422,
        )


class ComprobantesSeguridadYConsultasTests(ComprobantesBaseTestCase):
    def test_superusuario_puede_editar_en_pagina_lista(self):
        superusuario = Usuario.objects.create_superuser(
            username="superuser_comp",
            password=secrets.token_urlsafe(16),
        )
        self.client.force_login(superusuario)

        respuesta = self.client.get(reverse("comprobantes:lista"))

        self.assertEqual(respuesta.status_code, 200)
        self.assertTrue(respuesta.context["puede_editar"])

    def test_pagina_lista_exige_rol_de_lectura_y_oculta_edicion_a_consulta(self):
        url = reverse("comprobantes:lista")
        self.assertEqual(self.client.get(url).status_code, 302)

        self.client.force_login(self.consulta)
        respuesta_consulta = self.client.get(url)
        self.assertEqual(respuesta_consulta.status_code, 200)
        self.assertFalse(respuesta_consulta.context["puede_editar"])
        self.assertContains(respuesta_consulta, 'data-puede-editar="false"')
        self.assertNotContains(respuesta_consulta, "btn-nuevo-comprobante")
        self.assertNotContains(respuesta_consulta, "btn-confirmar-detalle")
        self.assertNotContains(respuesta_consulta, "modal-anular-comprobante")

        self.client.force_login(self.contador)
        respuesta_contador = self.client.get(url)
        self.assertEqual(respuesta_contador.status_code, 200)
        self.assertTrue(respuesta_contador.context["puede_editar"])
        self.assertContains(respuesta_contador, 'data-puede-editar="true"')
        self.assertContains(respuesta_contador, "btn-nuevo-comprobante")
        self.assertContains(respuesta_contador, "btn-editar-detalle")
        self.assertContains(respuesta_contador, "btn-confirmar-detalle")
        self.assertContains(respuesta_contador, "btn-anular-detalle")

    def test_pagina_lista_renderiza_filtros_formulario_y_urls_ajax(self):
        self.client.force_login(self.contador)
        url_confirmar = reverse("comprobantes:confirmar_json", args=(0,)).replace(
            "/0/confirmar/", "/{id}/confirmar/", 1
        )
        url_anular = reverse("comprobantes:anular_json", args=(0,)).replace(
            "/0/anular/", "/{id}/anular/", 1
        )

        respuesta = self.client.get(reverse("comprobantes:lista"))

        self.assertEqual(respuesta.status_code, 200)
        self.assertTemplateUsed(respuesta, "comprobantes/lista.html")
        for elemento in (
            'id="tabla-comprobantes"',
            'id="comprobantes-config"',
            'id="filtro-tipo-comprobante"',
            'id="filtro-estado-comprobante"',
            'id="filtro-fecha-desde"',
            'id="filtro-fecha-hasta"',
            'id="modal-detalle-comprobante"',
            'id="form-comprobante"',
            'id="modal-anular-comprobante"',
            'id="anular-comprobante-motivo"',
            'data-url-datos="{}"'.format(reverse("comprobantes:datatable_json")),
            'data-url-crear="{}"'.format(reverse("comprobantes:crear_json")),
        ):
            with self.subTest(elemento=elemento):
                self.assertContains(respuesta, elemento)
        self.assertContains(
            respuesta,
            'data-url-confirmar="{}"'.format(url_confirmar),
        )
        self.assertContains(
            respuesta,
            'data-url-anular="{}"'.format(url_anular),
        )
        self.assertNotContains(respuesta, 'type="application/json"')
        self.assertNotContains(respuesta, " style=")

    def test_endpoints_exigen_autenticacion_y_respetan_roles(self):
        self.client.force_login(self.contador)
        comp_id = self._post_json(
            reverse("comprobantes:crear_json"),
            self._payload_valido(),
        ).json()["data"]["id"]
        self.client.logout()

        # Sin sesión -> 401 en todos los endpoints JSON.
        rutas_get = [
            reverse("comprobantes:datatable_json"),
            reverse("comprobantes:cuentas_json"),
            reverse("comprobantes:detalle_json", args=[comp_id]),
        ]
        for url in rutas_get:
            self.assertEqual(self.client.get(url).status_code, 401)

        rutas_post = [
            reverse("comprobantes:crear_json"),
            reverse("comprobantes:editar_json", args=[comp_id]),
            reverse("comprobantes:confirmar_json", args=[comp_id]),
            reverse("comprobantes:anular_json", args=[comp_id]),
        ]
        for url in rutas_post:
            self.assertEqual(self._post_json(url, {}).status_code, 401)

        # Rol consulta puede leer, pero recibe 403 al intentar modificar.
        self.client.force_login(self.consulta)
        for url in rutas_get:
            self.assertEqual(self.client.get(url).status_code, 200)
        for url in rutas_post:
            self.assertEqual(self._post_json(url, {}).status_code, 403)

    def test_datatable_y_catalogo_cuentas_filtran_correctamente(self):
        self.client.force_login(self.contador)
        self._post_json(
            reverse("comprobantes:crear_json"),
            self._payload_valido(
                tipo=TipoComprobanteChoices.INGRESO,
                fecha="2026-12-05",
                concepto="Ingreso por matrícula",
                confirmar=True,
                lineas=[
                    {"cuenta_id": self.cuenta_caja.id, "debe": "300.00", "haber": "0.00"},
                    {"cuenta_id": self.cuenta_ingresos.id, "debe": "0.00", "haber": "300.00"},
                ],
            ),
        )
        self._post_json(
            reverse("comprobantes:crear_json"),
            self._payload_valido(
                tipo=TipoComprobanteChoices.EGRESO,
                fecha="2026-12-13",
                concepto="Pago de papelería",
                confirmar=False,
                lineas=[
                    {"cuenta_id": self.cuenta_gastos.id, "debe": "120.00", "haber": "0.00"},
                    {"cuenta_id": self.cuenta_caja.id, "debe": "0.00", "haber": "120.00"},
                ],
            ),
        )

        # Filtro por tipo y rango de fechas en DataTable + totales acumulados.
        resp_dt = self.client.get(
            reverse("comprobantes:datatable_json"),
            {"tipo": "egreso", "fecha_desde": "2026-12-10"},
        )
        self.assertEqual(resp_dt.status_code, 200)
        dt_json = resp_dt.json()
        self.assertEqual(dt_json["recordsTotal"], 2)
        self.assertEqual(dt_json["recordsFiltered"], 1)
        self.assertEqual(dt_json["data"][0]["concepto"], "Pago de papelería")
        self.assertEqual(dt_json["totales"]["total_debe"], "120.00")
        self.assertEqual(dt_json["totales"]["total_haber"], "120.00")

        # Catálogo de cuentas solo devuelve activas con acepta_movimientos=True.
        resp_cuentas = self.client.get(reverse("comprobantes:cuentas_json"), {"q": "9."})
        self.assertEqual(resp_cuentas.status_code, 200)
        codigos = {c["codigo"] for c in resp_cuentas.json()["data"]}
        self.assertIn("9.1.01", codigos)
        self.assertNotIn("9.1", codigos)
        self.assertNotIn("9.9.99", codigos)
