import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0003_sucursal"),
        ("inventario", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="loteinventario",
            name="sucursal",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.PROTECT,
                related_name="lotes_inventario",
                to="core.sucursal",
            ),
        ),
    ]
