import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ("core", "0001_initial"),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            state_operations=[
                migrations.CreateModel(
                    name="Ubicacion",
                    fields=[
                        (
                            "id",
                            models.BigAutoField(
                                auto_created=True,
                                primary_key=True,
                                serialize=False,
                                verbose_name="ID",
                            ),
                        ),
                        ("ciudad", models.CharField(max_length=255)),
                        ("pais", models.CharField(default="Bolivia", max_length=255)),
                    ],
                    options={
                        "db_table": "ubicaciones",
                        "constraints": [
                            models.UniqueConstraint(
                                fields=("ciudad", "pais"),
                                name="ubicacion_ciudad_pais_unicos",
                            )
                        ],
                    },
                ),
                migrations.CreateModel(
                    name="Persona",
                    fields=[
                        (
                            "id",
                            models.BigAutoField(
                                auto_created=True,
                                primary_key=True,
                                serialize=False,
                                verbose_name="ID",
                            ),
                        ),
                        ("created_at", models.DateTimeField(blank=True, null=True)),
                        ("updated_at", models.DateTimeField(blank=True, null=True)),
                        ("nombre", models.CharField(max_length=255)),
                        (
                            "tipo",
                            models.CharField(
                                choices=[("persona", "Persona"), ("empresa", "Empresa")],
                                default="persona",
                                max_length=10,
                            ),
                        ),
                        (
                            "telefono",
                            models.CharField(blank=True, max_length=255, null=True, unique=True),
                        ),
                        (
                            "email",
                            models.EmailField(blank=True, max_length=255, null=True, unique=True),
                        ),
                        ("direccion", models.TextField(blank=True, null=True)),
                        ("activo", models.BooleanField(default=True)),
                        ("ci", models.CharField(blank=True, max_length=255, null=True, unique=True)),
                        ("nit", models.CharField(blank=True, max_length=255, null=True)),
                        (
                            "ubicacion",
                            models.ForeignKey(
                                blank=True,
                                null=True,
                                on_delete=django.db.models.deletion.SET_NULL,
                                to="cartera.ubicacion",
                            ),
                        ),
                    ],
                    options={
                        "db_table": "personas",
                        "constraints": [
                            models.CheckConstraint(
                                condition=models.Q(("tipo__in", ["persona", "empresa"])),
                                name="persona_tipo_valido",
                            )
                        ],
                    },
                ),
                migrations.CreateModel(
                    name="PersonaRol",
                    fields=[
                        (
                            "id",
                            models.BigAutoField(
                                auto_created=True,
                                primary_key=True,
                                serialize=False,
                                verbose_name="ID",
                            ),
                        ),
                        (
                            "rol",
                            models.CharField(
                                choices=[("cliente", "Cliente"), ("proveedor", "Proveedor")],
                                max_length=9,
                            ),
                        ),
                        (
                            "persona",
                            models.ForeignKey(
                                on_delete=django.db.models.deletion.CASCADE,
                                related_name="roles",
                                to="cartera.persona",
                            ),
                        ),
                    ],
                    options={
                        "db_table": "persona_roles",
                        "constraints": [
                            models.UniqueConstraint(
                                fields=("persona", "rol"),
                                name="persona_rol_unico",
                            ),
                            models.CheckConstraint(
                                condition=models.Q(("rol__in", ["cliente", "proveedor"])),
                                name="persona_rol_valido",
                            ),
                        ],
                    },
                ),
            ],
        ),
    ]
