from datetime import date, timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction

from cartera.models import Cliente, Proveedor
from operaciones.models import Compra, Producto, Venta
from operaciones.services import crear_compra, registrar_venta

Usuario = get_user_model()

PRODUCTOS_SEMILLA = (
    (
        "ORG-001",
        "Quinua Real Orgánica 1kg",
        "Granos",
        "bolsa",
        Decimal("22.00"),
        Decimal("35.00"),
        Decimal("10.00"),
        True,
    ),
    (
        "ORG-002",
        "Miel de Abeja Pura 500g",
        "Endulzantes",
        "frasco",
        Decimal("28.00"),
        Decimal("45.00"),
        Decimal("8.00"),
        True,
    ),
    (
        "ORG-003",
        "Café Orgánico Yungas 250g",
        "Bebidas",
        "bolsa",
        Decimal("30.00"),
        Decimal("48.00"),
        Decimal("6.00"),
        True,
    ),
    (
        "ORG-004",
        "Chía Orgánica 500g",
        "Semillas",
        "bolsa",
        Decimal("18.00"),
        Decimal("30.00"),
        Decimal("10.00"),
        True,
    ),
    (
        "ORG-005",
        "Aceite de Coco Virgen 300ml",
        "Aceites",
        "frasco",
        Decimal("36.00"),
        Decimal("58.00"),
        Decimal("5.00"),
        True,
    ),
    (
        "ORG-006",
        "Amaranto Pop Orgánico 250g",
        "Cereales",
        "bolsa",
        Decimal("12.00"),
        Decimal("20.00"),
        Decimal("10.00"),
        True,
    ),
)


class Command(BaseCommand):
    help = (
        "Carga de forma idempotente productos, compras y ventas POS de prueba "
        "(con lotes PEPS y asientos)."
    )

    def handle(self, *args, **options):
        usuario = (
            Usuario.objects.filter(is_superuser=True).order_by("id").first()
            or Usuario.objects.order_by("id").first()
        )
        if usuario is None:
            self.stdout.write(
                self.style.WARNING(
                    "No existen usuarios en el sistema; se omite seed de operaciones."
                )
            )
            return

        with transaction.atomic():
            productos = {}
            creados_prod = 0
            for (
                codigo,
                nombre,
                categoria,
                unidad,
                p_compra,
                p_venta,
                stock_min,
                perecedero,
            ) in PRODUCTOS_SEMILLA:
                prod, created = Producto.objects.get_or_create(
                    codigo=codigo,
                    defaults={
                        "nombre": nombre,
                        "categoria": categoria,
                        "unidad_medida": unidad,
                        "precio_compra": p_compra,
                        "precio_venta": p_venta,
                        "stock_minimo": stock_min,
                        "perecedero": perecedero,
                        "activo": True,
                    },
                )
                productos[codigo] = prod
                if created:
                    creados_prod += 1

            proveedor_1 = Proveedor.objects.order_by("id").first()
            if proveedor_1 is None:
                proveedor_1, _ = Proveedor.objects.get_or_create(
                    codigo="PROV-OPS-01",
                    defaults={
                        "nombre": "Asociación Productores del Altiplano",
                        "nit": "2045012019",
                        "ciudad": "La Paz",
                        "pais": "Bolivia",
                        "activo": True,
                    },
                )
            proveedor_2 = (
                Proveedor.objects.exclude(pk=proveedor_1.pk).order_by("id").first() or proveedor_1
            )

            cliente_1 = Cliente.objects.order_by("id").first()
            if cliente_1 is None:
                cliente_1, _ = Cliente.objects.get_or_create(
                    codigo="CLI-OPS-01",
                    defaults={
                        "nombre": "Mercado Saludable Centro S.R.L.",
                        "tipo": "empresa",
                        "nit": "3012984015",
                        "ciudad": "Santa Cruz",
                        "pais": "Bolivia",
                        "activo": True,
                    },
                )

            hoy = date.today()
            caducidad_larga = (hoy + timedelta(days=180)).isoformat()
            caducidad_corta = (hoy + timedelta(days=5)).isoformat()
            vencimiento = (hoy + timedelta(days=30)).isoformat()

            compras_creadas = 0
            if not Compra.objects.exists():
                crear_compra(
                    {
                        "proveedor_id": proveedor_1.id,
                        "fecha": (hoy - timedelta(days=5)).isoformat(),
                        "numero_factura": "FAC-COMP-1001",
                        "con_factura": True,
                        "condicion_pago": "contado",
                        "metodo_pago": "transferencia",
                        "recibir_inmediato": True,
                        "observaciones": "Abastecimiento inicial orgánico (seed)",
                        "detalles": [
                            {
                                "producto_id": productos["ORG-001"].id,
                                "cantidad": "25.00",
                                "costo_unitario": "22.00",
                                "fecha_caducidad": caducidad_larga,
                            },
                            {
                                "producto_id": productos["ORG-002"].id,
                                "cantidad": "15.00",
                                "costo_unitario": "28.00",
                                "fecha_caducidad": caducidad_corta,
                            },
                            {
                                "producto_id": productos["ORG-003"].id,
                                "cantidad": "20.00",
                                "costo_unitario": "30.00",
                                "fecha_caducidad": caducidad_larga,
                            },
                        ],
                    },
                    usuario,
                )
                crear_compra(
                    {
                        "proveedor_id": proveedor_2.id,
                        "fecha": (hoy - timedelta(days=3)).isoformat(),
                        "fecha_vencimiento": vencimiento,
                        "numero_factura": "FAC-COMP-1002",
                        "con_factura": True,
                        "condicion_pago": "credito",
                        "metodo_pago": "transferencia",
                        "recibir_inmediato": True,
                        "observaciones": "Compra a crédito con factura (seed)",
                        "detalles": [
                            {
                                "producto_id": productos["ORG-004"].id,
                                "cantidad": "30.00",
                                "costo_unitario": "18.00",
                                "fecha_caducidad": caducidad_larga,
                            },
                            {
                                "producto_id": productos["ORG-005"].id,
                                "cantidad": "12.00",
                                "costo_unitario": "36.00",
                                "fecha_caducidad": caducidad_larga,
                            },
                            {
                                "producto_id": productos["ORG-006"].id,
                                "cantidad": "40.00",
                                "costo_unitario": "12.00",
                                "fecha_caducidad": caducidad_larga,
                            },
                        ],
                    },
                    usuario,
                )
                compras_creadas = 2

            ventas_creadas = 0
            if not Venta.objects.exists():
                registrar_venta(
                    {
                        "fecha": (hoy - timedelta(days=2)).isoformat(),
                        "condicion_pago": "contado",
                        "metodo_pago": "efectivo",
                        "con_factura": True,
                        "observaciones": "Venta POS mostrador al contado (seed)",
                        "detalles": [
                            {
                                "producto_id": productos["ORG-001"].id,
                                "cantidad": "4.00",
                                "precio_unitario": "35.00",
                            },
                            {
                                "producto_id": productos["ORG-002"].id,
                                "cantidad": "2.00",
                                "precio_unitario": "45.00",
                            },
                        ],
                    },
                    usuario,
                )
                registrar_venta(
                    {
                        "fecha": (hoy - timedelta(days=1)).isoformat(),
                        "fecha_vencimiento": vencimiento,
                        "cliente_id": cliente_1.id,
                        "condicion_pago": "credito",
                        "metodo_pago": "transferencia",
                        "con_factura": True,
                        "observaciones": "Venta POS mayorista a crédito (seed)",
                        "detalles": [
                            {
                                "producto_id": productos["ORG-003"].id,
                                "cantidad": "5.00",
                                "precio_unitario": "48.00",
                            },
                            {
                                "producto_id": productos["ORG-005"].id,
                                "cantidad": "3.00",
                                "precio_unitario": "58.00",
                            },
                        ],
                    },
                    usuario,
                )
                ventas_creadas = 2

        self.stdout.write(
            self.style.SUCCESS(
                f"Seed operaciones completado: {creados_prod} productos nuevos, "
                f"{compras_creadas} compras y {ventas_creadas} ventas POS."
            )
        )
