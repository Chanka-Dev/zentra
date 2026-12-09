from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ("cartera", "0001_initial"),
        ("comprobantes", "0002_initial"),
        ("core", "0001_initial"),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            state_operations=[
                migrations.DeleteModel(name="PersonaRol"),
                migrations.DeleteModel(name="Persona"),
                migrations.DeleteModel(name="Ubicacion"),
            ],
        ),
    ]
