# Guía rápida: probar el backend de Zentra

Esta guía prepara el entorno, crea el esquema PostgreSQL desde las migraciones
de Django y ejecuta las pruebas automatizadas. No ejecutes el SQL MySQL original.

## ¿Qué hace el proyecto actualmente?

Zentra es, por ahora, la base de un backend Django para gestión contable e
inventario. Actualmente:

- Define y migra a PostgreSQL las 20 tablas del esquema acordado, separadas en
  aplicaciones como `core`, `cuentas`, `comprobantes`, `libros` e `inventario`.
- Mantiene en `core` el modelo `Usuario`; `cartera` es propietaria de las
  ubicaciones, personas y roles de cliente/proveedor. Las tablas existentes se
  conservan sin recrearlas al aplicar las migraciones de traslado.
- Carga 77 cuentas contables iniciales mediante una migración de datos, con sus
  niveles, naturaleza, condición de movimiento y relaciones padre-hijo.
- Incluye servicios de negocio para registrar ventas y recibir compras, con
  actualización de inventario y generación de asientos contables.
- Aplica reglas de inventario PEPS, validación de stock y balanceo de asientos;
  la suite actual prueba varias de esas reglas unitarias.
- Proporciona la configuración y las migraciones para iniciar y verificar la
  base de datos.

Todavía no tiene interfaz web ni endpoints/API CRUD para usar esas operaciones
desde el navegador. En `cartera` ya están los modelos de personas/clientes y
proveedores, pero faltan sus operaciones de gestión y los modelos/procesos de
cobros y pagos. `reportes` está preparada como módulo, pero sus funcionalidades
aún no están implementadas. Tampoco hay pruebas integrales que registren una
venta o reciban una compra en la base de datos.

## 1. Preparar Python

Desde la carpeta `zentra/`:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

En Windows, activa el entorno con:

```powershell
.venv\Scripts\Activate.ps1
```

## 2. Preparar PostgreSQL

Inicia PostgreSQL y crea un usuario de aplicación y una base de datos. En Linux,
abre una sesión administrativa de PostgreSQL:

```bash
sudo -u postgres psql
```

Dentro de `psql`, crea el rol y la base. Sustituye `elige_una_clave_local` por
una contraseña propia:

```sql
CREATE ROLE zentra_app LOGIN PASSWORD 'elige_una_clave_local';
CREATE DATABASE zentra OWNER zentra_app;
\q
```

Si ya existen el rol o la base, no repitas estos comandos; confirma que el rol
sea propietario de `zentra`.

## 3. Configurar `.env`

Crea el archivo local a partir de la plantilla solo si todavía no existe:

```bash
if [ ! -f .env ]; then cp .env.example .env; fi
```

En este checkout ya generé `.env` con una clave aleatoria y credenciales para
el rol local `zentra_app`; no vuelvas a copiar la plantilla ni cambies esos
valores. Continúa directamente con el paso 4.

Para una instalación nueva, genera una clave Django:

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Edita `.env` con la clave generada y los mismos datos del rol/base:

```dotenv
SECRET_KEY=pega_aqui_la_clave_generada
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost

DB_NAME=contabille
DB_USER=
DB_PASSWORD=
DB_HOST=127.0.0.1
DB_PORT=5432
```

No uses literalmente los valores de ejemplo para secretos. `.env` está excluido
de Git; conserva allí las credenciales y no las compartas.

## 4. Validar y aplicar migraciones

Ejecuta estos comandos desde `zentra/`, con el entorno virtual activado:

```bash
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py migrate --noinput
python manage.py showmigrations
```

Resultados esperados:

- `check`: `System check identified no issues`.
- `makemigrations`: `No changes detected`.
- `migrate`: las migraciones de `core`, `cuentas`, `inventario`,
  `comprobantes` y `libros` terminan con `OK`; `cuentas.0002_seed_plan_cuentas`
  carga las 77 cuentas iniciales.
- `showmigrations`: las siete migraciones aparecen marcadas con `[X]`.

La primera migración crea las 20 tablas y la migración de datos inserta las 77
cuentas con su jerarquía. Si vuelves a ejecutar `migrate`, Django indicará que
no hay migraciones pendientes.

## 5. Ejecutar las pruebas

```bash
python manage.py test
```

La suite actual debe terminar con `Ran 8 tests` y `OK`.

## 6. Iniciar el servidor (opcional)

```bash
python manage.py runserver
```

El servidor debe iniciar en `http://127.0.0.1:8000/`. Como todavía no hay
pantallas ni rutas de aplicación, Django muestra su página de bienvenida en la
raíz cuando `DEBUG=True`; esto solo confirma que el servidor responde, no que la
interfaz esté implementada.

## 7. Lógica de negocio disponible

Las operaciones se implementan como servicios Django, no como vistas ni
endpoints CRUD:

- `VentasService.registrar_venta` en `comprobantes/services/ventas.py` valida
  los artículos, descuentos y pago; calcula IVA e IT; consume lotes por PEPS;
  registra movimientos de inventario y genera la contabilización dentro de una
  transacción.
- `ComprasService.recibir_compra` en `comprobantes/services/compras.py` recibe
  compras pendientes de proveedores activos, crea/actualiza los lotes y el
  inventario, cambia el estado de la compra y contabiliza en una transacción.
- `InventarioService` en `inventario/services/inventario.py` contiene las reglas
  de entradas, salidas PEPS, mermas y ajustes.
- `ContabilidadService` en `comprobantes/services/contabilidad.py` calcula los
  impuestos y valida que los asientos estén balanceados.

La suite automatizada actual cubre reglas unitarias de impuestos, balanceo de
asientos y PEPS (incluyendo stock insuficiente y cantidades fraccionarias). No
es una prueba integral que registre una venta o reciba una compra en la base de
datos; tampoco hay endpoints CRUD o interfaz para hacerlo desde el navegador.

## 8. Problemas comunes

- **Error de `SECRET_KEY`:** confirma que `.env` está en la raíz de `zentra/` y
  que `SECRET_KEY` tiene un valor propio, no el texto de plantilla.
- **Error de autenticación PostgreSQL:** revisa `DB_USER`, `DB_PASSWORD`,
  `DB_HOST` y `DB_PORT`; la contraseña debe coincidir con la asignada al rol.
- **La base no existe:** crea `zentra` y verifica que `zentra_app` sea su dueño.
- Si PostgreSQL responde `no existe la base de datos «zentra»`, ejecuta
  `CREATE DATABASE zentra OWNER zentra_app;` desde una sesión administrativa de
  PostgreSQL y vuelve a correr `python manage.py migrate --noinput`.
- **No conecta PostgreSQL:** comprueba que el servicio esté iniciado y que el
  puerto configurado esté escuchando.
