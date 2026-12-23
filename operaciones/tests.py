import json
import secrets
from datetime import date, timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from django.urls import get_script_prefix, reverse, set_script_prefix

from cartera.models import Cliente, CuentaCartera, EstadoCarteraChoices, Proveedor
from cartera.services import registrar_movimiento_cartera
from comprobantes.models import EstadoComprobanteChoices
from operaciones.models import (
    Compra,
    EstadoCompraChoices,
    EstadoLoteChoices,
    EstadoVentaChoices,
    LoteInventario,
    MovimientoInventario,
    Producto,
    TipoMovimientoInventarioChoices,
    Venta,
)
from operaciones.services import (
    ErrorValidacionOperacion,
    ingresar_lote,
    registrar_venta,
    stock_disponible_producto,
)

Usuario = get_user_model()


class OperacionesIntegracionTests(TestCase):
    def setUp(self):
        clave = f"Zentra_{secrets.token_urlsafe(12)}!9"
        self.admin = Usuario.objects.create_user(
            username="ops_admin", password=clave, rol=Usuario.Rol.ADMIN
        )
        self.contador = Usuario.objects.create_user(
            username="ops_contador", password=clave, rol=Usuario.Rol.CONTADOR
        )
        self.consulta = Usuario.objects.create_user(
            username="ops_consulta", password=clave, rol=Usuario.Rol.CONSULTA
        )
        self.proveedor = Proveedor.objects.create(
            codigo="PRV-T1", nombre="Proveedor Orgánico SA", activo=True
        )
        self.cliente = Cliente.objects.create(
            codigo="CLI-T1", nombre="Cliente Mayorista SRL", tipo="empresa", activo=True
        )
        self.producto = Producto.objects.create(
            codigo="PRD-001",
            nombre="Quinua Real 1kg",
            categoria="Granos",
            unidad_medida="bolsa",
            precio_compra=Decimal("20.00"),
            precio_venta=Decimal("40.00"),
            stock_minimo=Decimal("5.00"),
            perecedero=True,
            activo=True,
        )
        self.hoy = date.today()
        self.client.force_login(self.contador)

    def _post_json(self, url, payload):
        return self.client.post(url, data=json.dumps(payload), content_type="application/json")

    def test_crud_productos_y_permisos_por_rol(self):
        payload = {
            "codigo": "prd-002",
            "nombre": "Miel Pura 500g",
            "categoria": "Endulzantes",
            "unidad_medida": "frasco",
            "precio_compra": "25.00",
            "precio_venta": "45.00",
            "stock_minimo": "4.00",
            "perecedero": True,
        }
        self.client.force_login(self.consulta)
        self.assertEqual(self.client.get(reverse("operaciones:inventario")).status_code, 200)
        self.assertEqual(self.client.get(reverse("operaciones:productos_datos")).status_code, 200)
        self.assertEqual(
            self._post_json(reverse("operaciones:producto_crear"), payload).status_code, 403
        )

        self.client.force_login(self.contador)
        resp = self._post_json(reverse("operaciones:producto_crear"), payload)
        self.assertEqual(resp.status_code, 201)
        data = resp.json()["data"]
        self.assertEqual(data["codigo"], "PRD-002")

        resp_dup = self._post_json(reverse("operaciones:producto_crear"), payload)
        self.assertEqual(resp_dup.status_code, 422)

        resp_edit = self._post_json(
            reverse("operaciones:producto_editar", args=[data["id"]]),
            {**payload, "precio_venta": "50.00"},
        )
        self.assertEqual(resp_edit.status_code, 200)
        self.assertEqual(resp_edit.json()["data"]["precio_venta"], "50.00")

        resp_est = self._post_json(reverse("operaciones:producto_estado", args=[data["id"]]), {})
        self.assertEqual(resp_est.status_code, 200)
        self.assertFalse(resp_est.json()["data"]["activo"])

    def test_compra_con_factura_contado_cuadra_kardex_y_asiento(self):
        resp = self._post_json(
            reverse("operaciones:compra_crear"),
            {
                "proveedor_id": self.proveedor.id,
                "fecha": self.hoy.isoformat(),
                "numero_factura": "F-100",
                "con_factura": True,
                "condicion_pago": "contado",
                "metodo_pago": "efectivo",
                "recibir_inmediato": True,
                "detalles": [
                    {
                        "producto_id": self.producto.id,
                        "cantidad": "10.00",
                        "costo_unitario": "20.00",
                    }
                ],
            },
        )
        self.assertEqual(resp.status_code, 201)
        compra = Compra.objects.get(pk=resp.json()["data"]["id"])
        self.assertEqual(compra.estado, EstadoCompraChoices.RECIBIDA)
        self.assertEqual(compra.total, Decimal("200.00"))
        self.assertEqual(compra.credito_fiscal_iva, Decimal("26.00"))
        self.assertEqual(compra.subtotal_neto, Decimal("174.00"))
        self.assertIsNone(compra.cuenta_cartera)

        lote = LoteInventario.objects.get(compra=compra)
        self.assertEqual(lote.costo_unitario, Decimal("17.40"))
        self.assertEqual(lote.cantidad_actual, Decimal("10.00"))

        comp = compra.comprobante
        self.assertEqual(comp.estado, EstadoComprobanteChoices.CONFIRMADO)
        self.assertEqual(comp.total_debe, Decimal("200.00"))
        self.assertEqual(comp.total_haber, Decimal("200.00"))
        debe_inv = sum(
            linea.debe for linea in comp.lineas.all() if linea.cuenta.codigo == "1.1.3.04"
        )
        self.assertEqual(debe_inv, lote.cantidad_actual * lote.costo_unitario)
        self.assertEqual(
            sum(linea.debe for linea in comp.lineas.all() if linea.cuenta.codigo == "1.1.2.06"),
            Decimal("26.00"),
        )
        self.assertEqual(
            sum(linea.haber for linea in comp.lineas.all() if linea.cuenta.codigo == "1.1.1.01"),
            Decimal("200.00"),
        )

    def test_compra_sin_factura_credito_crea_cxp_y_asiento_sin_iva(self):
        venc = (self.hoy + timedelta(days=30)).isoformat()
        resp = self._post_json(
            reverse("operaciones:compra_crear"),
            {
                "proveedor_id": self.proveedor.id,
                "fecha": self.hoy.isoformat(),
                "fecha_vencimiento": venc,
                "con_factura": False,
                "condicion_pago": "credito",
                "recibir_inmediato": True,
                "detalles": [
                    {"producto_id": self.producto.id, "cantidad": "5.00", "costo_unitario": "10.00"}
                ],
            },
        )
        self.assertEqual(resp.status_code, 201)
        compra = Compra.objects.get(pk=resp.json()["data"]["id"])
        self.assertEqual(compra.credito_fiscal_iva, Decimal("0.00"))
        self.assertEqual(compra.subtotal_neto, Decimal("50.00"))
        self.assertIsNotNone(compra.cuenta_cartera)
        self.assertEqual(compra.cuenta_cartera.tipo, "por_pagar")
        self.assertEqual(compra.cuenta_cartera.monto_total, Decimal("50.00"))
        self.assertEqual(compra.cuenta_cartera.comprobante_id, compra.comprobante_id)

        comp = compra.comprobante
        self.assertEqual(
            sum(linea.haber for linea in comp.lineas.all() if linea.cuenta.codigo == "2.1.1"),
            Decimal("50.00"),
        )
        self.assertEqual(
            sum(linea.debe for linea in comp.lineas.all() if linea.cuenta.codigo == "1.1.2.06"),
            Decimal("0.00"),
        )

    def test_venta_pos_consume_peps_multilote_y_recalcula_en_servidor(self):
        lote_viejo = ingresar_lote(
            producto=self.producto,
            cantidad=Decimal("4.00"),
            costo_unitario_neto=Decimal("10.00"),
            fecha_ingreso=self.hoy - timedelta(days=10),
            usuario=self.contador,
            fecha_caducidad=self.hoy + timedelta(days=5),
        )
        lote_nuevo = ingresar_lote(
            producto=self.producto,
            cantidad=Decimal("6.00"),
            costo_unitario_neto=Decimal("15.00"),
            fecha_ingreso=self.hoy - timedelta(days=2),
            usuario=self.contador,
            fecha_caducidad=self.hoy + timedelta(days=60),
        )

        # Enviar totales falsos desde el cliente: el servidor los debe ignorar.
        resp = self._post_json(
            reverse("operaciones:venta_registrar"),
            {
                "fecha": self.hoy.isoformat(),
                "cliente_id": self.cliente.id,
                "condicion_pago": "credito",
                "fecha_vencimiento": (self.hoy + timedelta(days=15)).isoformat(),
                "con_factura": True,
                "subtotal": "0.01",
                "iva": "0.00",
                "it": "0.00",
                "total": "0.01",
                "detalles": [
                    {
                        "producto_id": self.producto.id,
                        "cantidad": "6.00",
                        "precio_unitario": "40.00",
                    }
                ],
            },
        )
        self.assertEqual(resp.status_code, 201)
        venta = Venta.objects.get(pk=resp.json()["data"]["id"])
        # Total real: 6 * 40 = 240.00; IVA 13% = 31.20; Neto = 208.80; IT 3% = 7.20
        self.assertEqual(venta.total, Decimal("240.00"))
        self.assertEqual(venta.debito_fiscal_iva, Decimal("31.20"))
        self.assertEqual(venta.subtotal_neto, Decimal("208.80"))
        self.assertEqual(venta.impuesto_it, Decimal("7.20"))
        # Costo PEPS exacto: 4 * 10 + 2 * 15 = 70.00
        self.assertEqual(venta.costo_total_peps, Decimal("70.00"))

        lote_viejo.refresh_from_db()
        lote_nuevo.refresh_from_db()
        self.assertEqual(lote_viejo.cantidad_actual, Decimal("0.00"))
        self.assertEqual(lote_viejo.estado, EstadoLoteChoices.AGOTADO)
        self.assertEqual(lote_nuevo.cantidad_actual, Decimal("4.00"))
        self.assertEqual(lote_nuevo.estado, EstadoLoteChoices.ACTIVO)

        # Comprobante contable cuadrado incluyendo IVA, IT y CMV/Inventario
        comp = venta.comprobante
        self.assertEqual(comp.total_debe, Decimal("317.20"))  # 240 + 7.20 + 70
        self.assertEqual(comp.total_haber, Decimal("317.20"))
        self.assertIsNotNone(venta.cuenta_cartera)
        self.assertEqual(venta.cuenta_cartera.tipo, "por_cobrar")
        self.assertEqual(venta.cuenta_cartera.monto_total, Decimal("240.00"))

    def test_venta_sin_factura_y_rechazo_stock_insuficiente(self):
        ingresar_lote(
            producto=self.producto,
            cantidad=Decimal("3.00"),
            costo_unitario_neto=Decimal("12.00"),
            fecha_ingreso=self.hoy,
            usuario=self.contador,
        )
        resp_fail = self._post_json(
            reverse("operaciones:venta_registrar"),
            {
                "fecha": self.hoy.isoformat(),
                "condicion_pago": "contado",
                "metodo_pago": "efectivo",
                "con_factura": False,
                "detalles": [{"producto_id": self.producto.id, "cantidad": "5.00"}],
            },
        )
        self.assertEqual(resp_fail.status_code, 422)
        self.assertEqual(stock_disponible_producto(self.producto), Decimal("3.00"))
        self.assertEqual(Venta.objects.count(), 0)

        resp_ok = self._post_json(
            reverse("operaciones:venta_registrar"),
            {
                "fecha": self.hoy.isoformat(),
                "condicion_pago": "contado",
                "metodo_pago": "qr",
                "con_factura": False,
                "detalles": [{"producto_id": self.producto.id, "cantidad": "2.00"}],
            },
        )
        self.assertEqual(resp_ok.status_code, 201)
        venta = Venta.objects.get(pk=resp_ok.json()["data"]["id"])
        self.assertEqual(venta.debito_fiscal_iva, Decimal("0.00"))
        self.assertEqual(venta.impuesto_it, Decimal("0.00"))
        self.assertEqual(venta.total, Decimal("80.00"))
        self.assertEqual(venta.subtotal_neto, Decimal("80.00"))
        self.assertEqual(venta.costo_total_peps, Decimal("24.00"))

    def test_anulacion_venta_restaura_lotes_y_bloquea_con_cobros(self):
        lote = ingresar_lote(
            producto=self.producto,
            cantidad=Decimal("5.00"),
            costo_unitario_neto=Decimal("10.00"),
            fecha_ingreso=self.hoy,
            usuario=self.contador,
        )
        resp = self._post_json(
            reverse("operaciones:venta_registrar"),
            {
                "fecha": self.hoy.isoformat(),
                "cliente_id": self.cliente.id,
                "condicion_pago": "credito",
                "fecha_vencimiento": (self.hoy + timedelta(days=10)).isoformat(),
                "con_factura": True,
                "detalles": [{"producto_id": self.producto.id, "cantidad": "5.00"}],
            },
        )
        venta = Venta.objects.get(pk=resp.json()["data"]["id"])
        lote.refresh_from_db()
        self.assertEqual(lote.estado, EstadoLoteChoices.AGOTADO)

        resp_anu = self._post_json(
            reverse("operaciones:venta_anular", args=[venta.id]),
            {"motivo": "Error de digitación"},
        )
        self.assertEqual(resp_anu.status_code, 200)
        venta.refresh_from_db()
        lote.refresh_from_db()
        venta.comprobante.refresh_from_db()
        venta.cuenta_cartera.refresh_from_db()
        self.assertEqual(venta.estado, EstadoVentaChoices.ANULADA)
        self.assertEqual(lote.cantidad_actual, Decimal("5.00"))
        self.assertEqual(lote.estado, EstadoLoteChoices.ACTIVO)
        self.assertEqual(venta.comprobante.estado, EstadoComprobanteChoices.ANULADO)
        self.assertEqual(venta.cuenta_cartera.estado, EstadoCarteraChoices.ANULADA)
        self.assertTrue(
            MovimientoInventario.objects.filter(
                lote=lote, tipo=TipoMovimientoInventarioChoices.ANULACION
            ).exists()
        )

        # Segunda venta con cobro parcial -> no debe dejar anular
        resp2 = self._post_json(
            reverse("operaciones:venta_registrar"),
            {
                "fecha": self.hoy.isoformat(),
                "cliente_id": self.cliente.id,
                "condicion_pago": "credito",
                "fecha_vencimiento": (self.hoy + timedelta(days=10)).isoformat(),
                "con_factura": True,
                "detalles": [{"producto_id": self.producto.id, "cantidad": "2.00"}],
            },
        )
        venta2 = Venta.objects.get(pk=resp2.json()["data"]["id"])
        registrar_movimiento_cartera(
            venta2.cuenta_cartera_id,
            {"fecha": self.hoy.isoformat(), "monto": "10.00", "metodo_pago": "efectivo"},
            self.contador,
        )
        resp_bloqueo = self._post_json(
            reverse("operaciones:venta_anular", args=[venta2.id]),
            {"motivo": "Intento inválido"},
        )
        self.assertEqual(resp_bloqueo.status_code, 422)

    def test_anulacion_compra_bloquea_si_lote_consumido(self):
        resp = self._post_json(
            reverse("operaciones:compra_crear"),
            {
                "proveedor_id": self.proveedor.id,
                "fecha": self.hoy.isoformat(),
                "con_factura": False,
                "condicion_pago": "contado",
                "recibir_inmediato": True,
                "detalles": [
                    {"producto_id": self.producto.id, "cantidad": "5.00", "costo_unitario": "10.00"}
                ],
            },
        )
        compra_id = resp.json()["data"]["id"]
        self._post_json(
            reverse("operaciones:venta_registrar"),
            {
                "fecha": self.hoy.isoformat(),
                "condicion_pago": "contado",
                "con_factura": False,
                "detalles": [{"producto_id": self.producto.id, "cantidad": "1.00"}],
            },
        )
        resp_anu = self._post_json(
            reverse("operaciones:compra_anular", args=[compra_id]),
            {"motivo": "Intento con lote consumido"},
        )
        self.assertEqual(resp_anu.status_code, 422)

    def test_merma_y_ajuste_lote(self):
        lote = ingresar_lote(
            producto=self.producto,
            cantidad=Decimal("10.00"),
            costo_unitario_neto=Decimal("15.00"),
            fecha_ingreso=self.hoy,
            usuario=self.contador,
        )
        resp_merma = self._post_json(
            reverse("operaciones:lote_merma", args=[lote.id]),
            {"cantidad": "2.00", "motivo": "Producto dañado"},
        )
        self.assertEqual(resp_merma.status_code, 200)
        self.assertIsNotNone(resp_merma.json()["data"]["comprobante_numero"])
        lote.refresh_from_db()
        self.assertEqual(lote.cantidad_actual, Decimal("8.00"))

        resp_ajuste = self._post_json(
            reverse("operaciones:lote_ajustar", args=[lote.id]),
            {"nueva_cantidad": "9.00", "motivo": "Conteo físico"},
        )
        self.assertEqual(resp_ajuste.status_code, 200)
        lote.refresh_from_db()
        self.assertEqual(lote.cantidad_actual, Decimal("9.00"))

        with self.assertRaises(ErrorValidacionOperacion):
            ingresar_lote(
                producto=self.producto,
                cantidad=Decimal("1.00"),
                costo_unitario_neto=Decimal("10.00"),
                fecha_ingreso=self.hoy,
                usuario=self.contador,
                fecha_caducidad=self.hoy - timedelta(days=1),
            )

    def test_csp_y_subruta_en_plantillas(self):
        urls = [
            reverse(name)
            for name in ("operaciones:inventario", "operaciones:compras", "operaciones:pos")
        ]
        anterior = get_script_prefix()
        set_script_prefix("/contable/")
        self.addCleanup(set_script_prefix, anterior)

        for url in urls:
            resp = self.client.get(url)
            self.assertEqual(resp.status_code, 200)
            html = resp.content.decode()
            self.assertNotIn("onclick=", html)
            self.assertNotIn(" style=", html)
            self.assertNotIn("https://", html)
            self.assertIn("/contable/operaciones/", html)
            if url.endswith("/inventario/"):
                self.assertNotIn('id="modalLote"', html)
                self.assertNotIn('id="btn-ingresar-lote"', html)
                self.assertIn('href="/contable/operaciones/compras/"', html)
            if url.endswith("/compras/"):
                self.assertIn('id="modalNuevoProductoCompra"', html)
                self.assertIn(
                    'data-url-producto-crear="/contable/operaciones/inventario/productos/crear/"',
                    html,
                )
            if url.endswith("/pos/"):
                self.assertIn('id="modalNuevoClientePos"', html)
                self.assertIn(
                    'data-url-cliente-crear="/contable/cartera/api/clientes/crear/"',
                    html,
                )

    def test_kardex_datos_estructura_peps_y_saldo_inicial(self):
        ingresar_lote(
            producto=self.producto,
            cantidad=Decimal("10.00"),
            costo_unitario_neto=Decimal("10.00"),
            fecha_ingreso=date(2026, 12, 1),
            usuario=self.contador,
            referencia="COMP-2026-00001",
        )
        ingresar_lote(
            producto=self.producto,
            cantidad=Decimal("5.00"),
            costo_unitario_neto=Decimal("20.00"),
            fecha_ingreso=date(2026, 12, 5),
            usuario=self.contador,
            referencia="COMP-2026-00002",
        )
        registrar_venta(
            {
                "fecha": "2026-12-06",
                "condicion_pago": "contado",
                "metodo_pago": "efectivo",
                "con_factura": True,
                "detalles": [
                    {
                        "producto_id": self.producto.id,
                        "cantidad": "4.00",
                        "precio_unitario": "35.00",
                    }
                ],
            },
            self.contador,
        )

        resp = self.client.get(
            reverse("operaciones:kardex_datos"),
            {"producto_id": self.producto.id, "fecha_desde": "2026-12-05"},
        )
        self.assertEqual(resp.status_code, 200)
        body = resp.json()
        self.assertTrue(body["ok"])
        self.assertEqual(body["saldo_inicial"]["cantidad"], "10.00")
        self.assertEqual(body["saldo_inicial"]["total"], "100.00")
        self.assertEqual(len(body["data"]), 2)
        entrada, salida = body["data"]
        self.assertTrue(entrada["es_entrada"])
        self.assertEqual(entrada["entrada_cant"], "5.00")
        self.assertEqual(entrada["saldo_cant"], "15.00")
        self.assertEqual(entrada["saldo_total"], "200.00")
        self.assertFalse(salida["es_entrada"])
        self.assertEqual(salida["salida_cant"], "4.00")
        self.assertEqual(salida["salida_pu"], "10.00")
        self.assertEqual(salida["saldo_cant"], "11.00")
        self.assertEqual(salida["saldo_total"], "160.00")
        self.assertEqual(body["resumen"]["saldo_final_cant"], "11.00")
        self.assertEqual(body["resumen"]["saldo_final_total"], "160.00")

    def test_venta_pos_genera_asiento_con_debe_antes_que_haber(self):
        ingresar_lote(
            producto=self.producto,
            cantidad=Decimal("5.00"),
            costo_unitario_neto=Decimal("10.00"),
            fecha_ingreso=date(2026, 12, 1),
            usuario=self.contador,
            referencia="COMP-2026-00050",
        )
        venta = registrar_venta(
            {
                "fecha": "2026-12-18",
                "condicion_pago": "contado",
                "metodo_pago": "efectivo",
                "con_factura": True,
                "detalles": [
                    {
                        "producto_id": self.producto.id,
                        "cantidad": "2.00",
                        "precio_unitario": "25.00",
                    }
                ],
            },
            self.contador,
        )
        comp = venta.comprobante
        lineas_bd = list(comp.lineas.order_by("orden", "id"))
        banderas_bd = [0 if linea.debe > Decimal("0.00") else 1 for linea in lineas_bd]
        self.assertEqual(banderas_bd, sorted(banderas_bd))

        resp_det = self.client.get(reverse("comprobantes:detalle_json", args=(comp.id,)))
        self.assertEqual(resp_det.status_code, 200)
        lineas_det = resp_det.json()["data"]["lineas"]
        banderas_det = [
            0 if Decimal(linea["debe"]) > Decimal("0.00") else 1 for linea in lineas_det
        ]
        self.assertEqual(banderas_det, sorted(banderas_det))

        resp_diario = self.client.get(
            reverse("libros:diario_json"),
            {"fecha_desde": "2026-12-18", "fecha_hasta": "2026-12-18"},
        )
        self.assertEqual(resp_diario.status_code, 200)
        lineas_diario = resp_diario.json()["data"][0]["lineas"]
        banderas_diario = [
            0 if Decimal(linea["debe"]) > Decimal("0.00") else 1 for linea in lineas_diario
        ]
        self.assertEqual(banderas_diario, sorted(banderas_diario))

    def test_js_operaciones_no_duplica_prefijo_moneda(self):
        from pathlib import Path

        from django.conf import settings

        for archivo in ("inventario.js", "compras.js", "pos.js"):
            ruta = Path(settings.BASE_DIR) / "static" / "js" / "modulos" / archivo
            contenido = ruta.read_text(encoding="utf-8")
            self.assertNotIn('"Bs " + Contable.moneda', contenido, msg=archivo)
            self.assertIn("Contable.moneda(v, tipo)", contenido, msg=archivo)

    def test_comando_seed_operaciones_idempotente(self):
        call_command("cargar_datos_operaciones_prueba")
        prods_1 = Producto.objects.count()
        comps_1 = Compra.objects.count()
        ventas_1 = Venta.objects.count()
        cartera_1 = CuentaCartera.objects.count()
        self.assertGreaterEqual(prods_1, 6)
        self.assertEqual(comps_1, 2)
        self.assertEqual(ventas_1, 2)
        self.assertEqual(cartera_1, 2)

        call_command("cargar_datos_operaciones_prueba")
        self.assertEqual(Producto.objects.count(), prods_1)
        self.assertEqual(Compra.objects.count(), comps_1)
        self.assertEqual(Venta.objects.count(), ventas_1)
        self.assertEqual(CuentaCartera.objects.count(), cartera_1)
