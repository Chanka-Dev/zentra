import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("cartera", "0001_initial"),
        ("comprobantes", "0002_initial"),
        ("core", "0002_move_persona_models_to_cartera"),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            state_operations=[
                migrations.AlterField(
                    model_name="compra",
                    name="proveedor",
                    field=models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="compras_como_proveedor",
                        to="cartera.persona",
                    ),
                ),
                migrations.AlterField(
                    model_name="gastooperativo",
                    name="proveedor",
                    field=models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="gastos_como_proveedor",
                        to="cartera.persona",
                    ),
                ),
                migrations.AlterField(
                    model_name="venta",
                    name="cliente",
                    field=models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="ventas_como_cliente",
                        to="cartera.persona",
                    ),
                ),
            ],
        ),
    ]
