import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("comprobantes", "0003_persona_model_ownership_in_cartera"),
        ("core", "0003_sucursal"),
    ]

    operations = [
        migrations.AddField(
            model_name="asientocontable",
            name="sucursal",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.PROTECT,
                related_name="asientos",
                to="core.sucursal",
            ),
        ),
        migrations.AddField(
            model_name="compra",
            name="sucursal",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.PROTECT,
                related_name="compras",
                to="core.sucursal",
            ),
        ),
        migrations.AddField(
            model_name="venta",
            name="sucursal",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.PROTECT,
                related_name="ventas",
                to="core.sucursal",
            ),
        ),
        migrations.AddField(
            model_name="gastooperativo",
            name="sucursal",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.PROTECT,
                related_name="gastos",
                to="core.sucursal",
            ),
        ),
    ]
