from django.db import migrations
from django.utils import timezone


CUENTAS = (
    ("1", "ACTIVO", "activo", "raiz", 1, "deudora"),
    ("1.1", "ACTIVO CORRIENTE", "activo", "grupo", 2, "deudora"),
    ("1.1.1", "ACTIVO DISPONIBLE", "activo", "subgrupo", 3, "deudora"),
    ("1.1.1.01", "CAJA MONEDA NACIONAL", "activo", "detalle", 4, "deudora"),
    ("1.1.1.02", "FONDO FIJO DE CAJA CHICA", "activo", "detalle", 4, "deudora"),
    ("1.1.1.04", "BANCO MONEDA NACIONAL", "activo", "detalle", 4, "deudora"),
    ("1.1.2", "ACTIVO EXIGIBLE", "activo", "subgrupo", 3, "deudora"),
    ("1.1.2.01", "CUENTAS POR COBRAR", "activo", "detalle", 4, "deudora"),
    ("1.1.2.02", "DOCUMENTOS POR COBRAR", "activo", "detalle", 4, "deudora"),
    ("1.1.2.06", "CREDITO FISCAL IVA", "activo", "detalle", 4, "deudora"),
    ("1.1.2.09", "IUE POR COMPENSAR", "activo", "detalle", 4, "deudora"),
    ("1.1.3", "ACTIVO REALIZABLE", "activo", "subgrupo", 3, "deudora"),
    ("1.1.3.01", "INVENTARIO INICIAL", "activo", "detalle", 4, "deudora"),
    ("1.1.3.02", "COMPRAS", "activo", "detalle", 4, "deudora"),
    ("1.1.3.03", "MERCADERIAS EN TRANSITO", "activo", "detalle", 4, "deudora"),
    ("1.1.3.04", "INVENTARIO PRODUCTOS ORGANICOS", "activo", "detalle", 4, "deudora"),
    ("1.2", "ACTIVO NO CORRIENTE", "activo", "grupo", 2, "deudora"),
    ("1.2.1", "BIENES DE USO", "activo", "subgrupo", 3, "deudora"),
    ("1.2.1.03", "MUEBLES Y ENSERES", "activo", "detalle", 4, "deudora"),
    ("1.2.1.04", "VEHICULOS", "activo", "detalle", 4, "deudora"),
    ("1.2.1.05", "EQUIPO DE COMPUTACION", "activo", "detalle", 4, "deudora"),
    ("1.2.1.06", "EQUIPO DE REFRIGERACION", "activo", "detalle", 4, "deudora"),
    ("2", "PASIVO", "pasivo", "raiz", 1, "acreedora"),
    ("2.1", "PASIVO CORRIENTE", "pasivo", "grupo", 2, "acreedora"),
    ("2.1.1", "CUENTAS POR PAGAR", "pasivo", "detalle", 3, "acreedora"),
    ("2.1.3", "DOCUMENTOS POR PAGAR", "pasivo", "detalle", 3, "acreedora"),
    ("2.1.5", "OBLIGACIONES CON EL PERSONAL", "pasivo", "subgrupo", 3, "acreedora"),
    ("2.1.5.01", "SUELDOS Y SALARIOS POR PAGAR", "pasivo", "detalle", 4, "acreedora"),
    ("2.1.5.02", "AGUINALDOS POR PAGAR", "pasivo", "detalle", 4, "acreedora"),
    ("2.1.6", "APORTES Y RETENCIONES POR PAGAR", "pasivo", "subgrupo", 3, "acreedora"),
    ("2.1.6.01", "CAJA NACIONAL DE SALUD", "pasivo", "detalle", 4, "acreedora"),
    ("2.1.6.04", "AFP", "pasivo", "detalle", 4, "acreedora"),
    ("2.1.7", "IMPUESTOS POR PAGAR", "pasivo", "subgrupo", 3, "acreedora"),
    ("2.1.7.01", "RC IVA DEPENDIENTES", "pasivo", "detalle", 4, "acreedora"),
    ("2.1.7.04", "IT POR PAGAR", "pasivo", "detalle", 4, "acreedora"),
    ("2.1.7.05", "IUE POR PAGAR", "pasivo", "detalle", 4, "acreedora"),
    ("2.1.7.06", "IT ACUMULADO POR PAGAR", "pasivo", "detalle", 4, "acreedora"),
    ("2.1.8", "DEBITO FISCAL IVA", "pasivo", "detalle", 3, "acreedora"),
    ("2.5", "DEPRECIACION ACUMULADA", "pasivo", "grupo", 2, "acreedora"),
    ("2.5.2", "DEPRECIACION ACUMULADA MUEBLES Y ENSERES", "pasivo", "detalle", 3, "acreedora"),
    ("2.5.4", "DEPRECIACION ACUMULADA EQUIPO DE COMPUTACION", "pasivo", "detalle", 3, "acreedora"),
    ("3", "PATRIMONIO", "patrimonio", "raiz", 1, "acreedora"),
    ("3.1", "CAPITAL SOCIAL", "patrimonio", "detalle", 2, "acreedora"),
    ("3.3", "UTILIDADES RETENIDAS", "patrimonio", "detalle", 2, "acreedora"),
    ("3.4", "PERDIDAS ACUMULADAS", "patrimonio", "detalle", 2, "deudora"),
    ("3.5", "UTILIDAD DE LA GESTION", "patrimonio", "detalle", 2, "acreedora"),
    ("3.6", "PERDIDA DE LA GESTION", "patrimonio", "detalle", 2, "deudora"),
    ("5", "CUENTAS DE INGRESOS", "ingreso", "raiz", 1, "acreedora"),
    ("5.1", "INGRESOS", "ingreso", "grupo", 2, "acreedora"),
    ("5.1.1", "INGRESOS DE OPERACION", "ingreso", "subgrupo", 3, "acreedora"),
    ("5.1.1.01", "VENTAS", "ingreso", "detalle", 4, "acreedora"),
    ("5.1.2", "OTROS INGRESOS", "ingreso", "subgrupo", 3, "acreedora"),
    ("5.1.2.01", "DESCUENTOS SOBRE COMPRAS", "ingreso", "detalle", 4, "acreedora"),
    ("5.1.2.02", "DEVOLUCION Y BONIFICACION SOBRE COMPRAS", "ingreso", "detalle", 4, "acreedora"),
    ("6", "EGRESOS", "gasto", "raiz", 1, "deudora"),
    ("6.1", "COSTO MERCADERIAS VENDIDAS", "gasto", "detalle", 2, "deudora"),
    ("6.2", "DEVOLUCION Y BONIFICACION SOBRE VENTAS", "gasto", "detalle", 2, "deudora"),
    ("6.3", "DESCUENTOS SOBRE VENTAS", "gasto", "detalle", 2, "deudora"),
    ("6.4", "GASTOS DE OPERACION", "gasto", "grupo", 2, "deudora"),
    ("6.4.1", "GASTOS ADMINISTRATIVOS Y DE VENTAS", "gasto", "subgrupo", 3, "deudora"),
    ("6.4.1.01", "ASEO Y LIMPIEZA", "gasto", "detalle", 4, "deudora"),
    ("6.4.1.02", "COMISIONES A VENDEDORES", "gasto", "detalle", 4, "deudora"),
    ("6.4.1.04", "FLETES Y TRANSPORTE", "gasto", "detalle", 4, "deudora"),
    ("6.4.1.05", "GASTOS DE EMPAQUE", "gasto", "detalle", 4, "deudora"),
    ("6.4.1.06", "MATERIAL DE ESCRITORIO", "gasto", "detalle", 4, "deudora"),
    ("6.4.1.07", "COMBUSTIBLES Y LUBRICANTES", "gasto", "detalle", 4, "deudora"),
    ("6.4.1.08", "ALQUILERES", "gasto", "detalle", 4, "deudora"),
    ("6.4.1.09", "SERVICIOS BASICOS", "gasto", "detalle", 4, "deudora"),
    ("6.4.1.10", "PUBLICIDAD Y MARKETING", "gasto", "detalle", 4, "deudora"),
    ("6.4.1.11", "MANTENIMIENTO Y REPARACIONES", "gasto", "detalle", 4, "deudora"),
    ("6.4.2", "IMPUESTOS FISCALES E INDIRECTOS", "gasto", "subgrupo", 3, "deudora"),
    ("6.4.2.01", "GASTO IT", "gasto", "detalle", 4, "deudora"),
    ("6.4.2.02", "SUELDOS Y SALARIOS", "gasto", "detalle", 4, "deudora"),
    ("6.4.2.03", "APORTES PATRONALES", "gasto", "detalle", 4, "deudora"),
    ("6.5", "GASTOS NO OPERACIONALES", "gasto", "grupo", 2, "deudora"),
    ("6.5.1", "PERDIDA POR MERMA", "gasto", "detalle", 3, "deudora"),
    ("6.5.2", "PERDIDA POR CADUCIDAD", "gasto", "detalle", 3, "deudora"),
)


def seed_plan_cuentas(apps, schema_editor):
    PlanCuenta = apps.get_model("cuentas", "PlanCuenta")
    cuentas = PlanCuenta.objects.using(schema_editor.connection.alias)
    cuentas_por_codigo = {}
    timestamp = timezone.now()

    for codigo, nombre, tipo, subtipo, nivel, naturaleza in CUENTAS:
        codigo_padre = codigo.rpartition(".")[0] if "." in codigo else None
        defaults = {
            "nombre": nombre,
            "tipo_cuenta": tipo,
            "subtipo": subtipo,
            "nivel": nivel,
            "acepta_movimientos": subtipo == "detalle",
            "activa": True,
            "naturaleza": naturaleza,
            "cuenta_padre_id": cuentas_por_codigo.get(codigo_padre),
            "created_at": timestamp,
            "updated_at": timestamp,
        }
        cuenta, _ = cuentas.get_or_create(codigo=codigo, defaults=defaults)
        cuentas_por_codigo[codigo] = cuenta.pk


class Migration(migrations.Migration):
    dependencies = [
        ("cuentas", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(
            seed_plan_cuentas,
            reverse_code=migrations.RunPython.noop,
        ),
    ]
