from datetime import date
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction

from cartera.models import (
    Cliente,
    CuentaCartera,
    MetodoPagoChoices,
    Proveedor,
    TipoCarteraChoices,
    TipoClienteChoices,
)
from cartera.services import crear_cuenta_cartera, registrar_movimiento_cartera

Usuario = get_user_model()


class Command(BaseCommand):
    help = "Carga datos de prueba idempotentes para clientes, proveedores y cartera (K-09/K-10)."

    def handle(self, *args, **options):
        with transaction.atomic():
            usuario = (
                Usuario.objects.filter(rol=Usuario.Rol.ADMIN).first()
                or Usuario.objects.filter(is_superuser=True).first()
                or Usuario.objects.get_or_create(
                    username="datos_prueba_cartera",
                    defaults={"rol": Usuario.Rol.CONTADOR, "is_active": False},
                )[0]
            )

            cli_1, _ = Cliente.objects.get_or_create(
                codigo="J05-CLI-001",
                defaults={
                    "nombre": "Cliente ficticio J-05",
                    "tipo": TipoClienteChoices.EMPRESA,
                    "ciudad": "La Paz",
                },
            )
            cli_2, _ = Cliente.objects.get_or_create(
                codigo="CLI-002",
                defaults={
                    "nombre": "Distribuidora Illimani S.R.L.",
                    "tipo": TipoClienteChoices.EMPRESA,
                    "nit": "4019283746",
                    "telefono": "22451010",
                    "email": "cobranzas@illimani.example",
                    "ciudad": "La Paz",
                },
            )
            cli_3, _ = Cliente.objects.get_or_create(
                codigo="CLI-003",
                defaults={
                    "nombre": "María Fernanda Quispe",
                    "tipo": TipoClienteChoices.PERSONA,
                    "ci": "6789123 LP",
                    "telefono": "71234567",
                    "email": "mquispe@example.com",
                    "ciudad": "El Alto",
                },
            )

            prov_1, _ = Proveedor.objects.get_or_create(
                codigo="J05-PROV-001",
                defaults={
                    "nombre": "Proveedor ficticio J-05",
                    "ciudad": "La Paz",
                },
            )
            prov_2, _ = Proveedor.objects.get_or_create(
                codigo="PROV-002",
                defaults={
                    "nombre": "Alimentos Andinos S.A.",
                    "nit": "1029384701",
                    "telefono": "44223344",
                    "email": "ventas@andinos.example",
                    "ciudad": "Cochabamba",
                },
            )

            definiciones = [
                (
                    {
                        "tipo": TipoCarteraChoices.POR_COBRAR,
                        "numero_documento": "CXC-2026-001",
                        "cliente_id": cli_1.id,
                        "fecha_emision": "2026-12-03",
                        "fecha_vencimiento": "2026-12-28",
                        "descripcion": "Venta a crédito de lote orgánico diciembre",
                        "monto_total": "3200.00",
                    },
                    [],
                ),
                (
                    {
                        "tipo": TipoCarteraChoices.POR_COBRAR,
                        "numero_documento": "CXC-2026-002",
                        "cliente_id": cli_2.id,
                        "fecha_emision": "2026-12-01",
                        "fecha_vencimiento": "2026-12-22",
                        "descripcion": "Pedido mayorista sucursal Sopocachi",
                        "monto_total": "5400.00",
                    },
                    [
                        {
                            "fecha": "2026-12-08",
                            "monto": Decimal("2400.00"),
                            "metodo_pago": MetodoPagoChoices.TRANSFERENCIA,
                            "referencia": "TRF-8801",
                            "observacion": "Anticipo bancario",
                        }
                    ],
                ),
                (
                    {
                        "tipo": TipoCarteraChoices.POR_COBRAR,
                        "numero_documento": "CXC-2026-003",
                        "cliente_id": cli_3.id,
                        "fecha_emision": "2026-11-25",
                        "fecha_vencimiento": "2026-12-05",
                        "descripcion": "Entrega de mercadería a crédito noviembre",
                        "monto_total": "1200.00",
                    },
                    [
                        {
                            "fecha": "2026-12-04",
                            "monto": Decimal("1200.00"),
                            "metodo_pago": MetodoPagoChoices.EFECTIVO,
                            "referencia": "REC-104",
                            "observacion": "Pago total al contado",
                        }
                    ],
                ),
                (
                    {
                        "tipo": TipoCarteraChoices.POR_COBRAR,
                        "numero_documento": "CXC-2026-004",
                        "cliente_id": cli_2.id,
                        "fecha_emision": "2026-11-20",
                        "fecha_vencimiento": "2026-12-10",
                        "descripcion": "Saldo pendiente de nota de entrega 045",
                        "monto_total": "1850.00",
                    },
                    [],
                ),
                (
                    {
                        "tipo": TipoCarteraChoices.POR_PAGAR,
                        "numero_documento": "CXP-2026-001",
                        "proveedor_id": prov_1.id,
                        "fecha_emision": "2026-12-02",
                        "fecha_vencimiento": "2026-12-30",
                        "descripcion": "Compra de inventario para reposición diciembre",
                        "monto_total": "8000.00",
                    },
                    [],
                ),
                (
                    {
                        "tipo": TipoCarteraChoices.POR_PAGAR,
                        "numero_documento": "CXP-2026-002",
                        "proveedor_id": prov_2.id,
                        "fecha_emision": "2026-12-01",
                        "fecha_vencimiento": "2026-12-20",
                        "descripcion": "Provisión de insumos y empaques biodegradables",
                        "monto_total": "5000.00",
                    },
                    [
                        {
                            "fecha": "2026-12-10",
                            "monto": Decimal("2000.00"),
                            "metodo_pago": MetodoPagoChoices.CHEQUE,
                            "referencia": "CHQ-310",
                            "observacion": "Primer pago programado",
                        }
                    ],
                ),
            ]

            creadas = 0
            existentes = 0
            for datos, pagos in definiciones:
                doc = datos["numero_documento"]
                if CuentaCartera.objects.filter(numero_documento=doc).exists():
                    existentes += 1
                    continue
                cuenta = crear_cuenta_cartera(datos, usuario)
                for pago in pagos:
                    fecha_pago = (
                        pago["fecha"]
                        if isinstance(pago["fecha"], str)
                        else date.isoformat(pago["fecha"])
                    )
                    registrar_movimiento_cartera(
                        cuenta.id,
                        {
                            "fecha": fecha_pago,
                            "monto": str(pago["monto"]),
                            "metodo_pago": pago["metodo_pago"],
                            "referencia": pago["referencia"],
                            "observacion": pago["observacion"],
                        },
                        usuario,
                    )
                creadas += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Datos de cartera listos: {creadas} cuentas creadas, {existentes} ya existentes."
            )
        )
