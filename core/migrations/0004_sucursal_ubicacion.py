import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("cartera", "0001_initial"),
        ("core", "0003_sucursal"),
    ]

    operations = [
        migrations.AddField(
            model_name="sucursal",
            name="ubicacion",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name="sucursales",
                to="cartera.ubicacion",
            ),
        ),
    ]
