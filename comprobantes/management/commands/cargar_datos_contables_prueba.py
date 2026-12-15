from datetime import date

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from cartera.models import Cliente, Proveedor, TipoClienteChoices
from comprobantes.management.commands.caso_contable_j05 import CASO_CONTABLE_J05
from comprobantes.models import Comprobante
from comprobantes.services import ErrorValidacionComprobante, crear_comprobante
from cuentas.models import PlanCuenta

Usuario = get_user_model()
USUARIO_PRUEBAS = "datos_prueba_f08"
CODIGO_CLIENTE_J05 = "J05-CLI-001"
CODIGO_PROVEEDOR_J05 = "J05-PROV-001"

CODIGOS_CUENTA_J05 = {
    codigo
    for _, _, _, _, _, lineas in CASO_CONTABLE_J05
    for codigo, _, _ in lineas
}


class Command(BaseCommand):
    help = "Carga el caso contable J-05 con 25 comprobantes de prueba."

    def handle(self, *args, **options):
        creados = 0
        existentes = 0

        with transaction.atomic():
            usuario, usuario_creado = Usuario.objects.get_or_create(
                username=USUARIO_PRUEBAS,
                defaults={
                    "rol": Usuario.Rol.CONTADOR,
                    "is_active": False,
                },
            )
            if usuario_creado:
                usuario.set_unusable_password()
                usuario.save(update_fields=["password"])

            cliente, _ = Cliente.objects.get_or_create(
                codigo=CODIGO_CLIENTE_J05,
                defaults={
                    "nombre": "Cliente ficticio J-05",
                    "tipo": TipoClienteChoices.EMPRESA,
                    "ciudad": "La Paz",
                },
            )
            proveedor, _ = Proveedor.objects.get_or_create(
                codigo=CODIGO_PROVEEDOR_J05,
                defaults={
                    "nombre": "Proveedor ficticio J-05",
                    "ciudad": "La Paz",
                },
            )

            cuentas = PlanCuenta.objects.in_bulk(
                CODIGOS_CUENTA_J05,
                field_name="codigo",
            )
            faltantes = sorted(CODIGOS_CUENTA_J05 - set(cuentas))
            if faltantes:
                raise CommandError(
                    "Faltan cuentas del plan contable requeridas por J-05: "
                    f"{', '.join(faltantes)}. Ejecuta primero `python manage.py migrate`."
                )

            cuentas_no_disponibles = sorted(
                cuenta.codigo
                for cuenta in cuentas.values()
                if not cuenta.activa or not cuenta.acepta_movimientos
            )
            if cuentas_no_disponibles:
                raise CommandError(
                    "Las siguientes cuentas deben estar activas y aceptar movimientos: "
                    f"{', '.join(cuentas_no_disponibles)}."
                )

            terceros = {"cliente": cliente, "proveedor": proveedor}
            for referencia, dia, tipo, concepto, tercero, lineas in CASO_CONTABLE_J05:
                if Comprobante.objects.filter(referencia=referencia).exists():
                    existentes += 1
                    continue

                datos = {
                    "tipo": tipo,
                    "fecha": date(2026, 12, dia),
                    "concepto": concepto,
                    "referencia": referencia,
                    "confirmar": True,
                    "lineas": [
                        {
                            "cuenta_id": cuentas[codigo].id,
                            "descripcion": concepto,
                            "debe": debe,
                            "haber": haber,
                        }
                        for codigo, debe, haber in lineas
                    ],
                }
                if tercero:
                    datos[f"{tercero}_id"] = terceros[tercero].id

                try:
                    crear_comprobante(datos, usuario)
                except ErrorValidacionComprobante as exc:
                    raise CommandError(
                        f"No se pudo cargar {referencia}: {exc.mensaje} {exc.errores}"
                    ) from exc
                creados += 1

        self.stdout.write(
            self.style.SUCCESS(
                "Caso contable J-05 listo: "
                f"{creados} comprobantes creados, {existentes} ya existentes; "
                f"{len(CODIGOS_CUENTA_J05)} cuentas verificadas, "
                "1 cliente y 1 proveedor disponibles."
            )
        )
