# Contable — Sistema Web de Gestión Contable

Proyecto integrador de la materia **Diseño Web II** (Ingeniería de Sistemas — UPDS), desarrollado por el equipo **Zentra**.  
**Docente:** Ing. Cristhian Fabian Saiquita Banda · **Entrega:** 20 de diciembre de 2026 · **Defensa:** lunes 21 de diciembre de 2026.

## 1. Qué es el proyecto

**Contable** es un sistema web de gestión contable basado en las funcionalidades de MONICA 8.5, organizado en 6 módulos contables más un módulo complementario de operaciones comerciales:

1. **Inicio y administración (`core`)**: login/logout, dashboard, información de la empresa, usuarios y roles básicos (`admin`, `contador`, `consulta`).
2. **Plan de cuentas (`cuentas`)**: código, nombre, descripción, tipo (`Activo`, `Pasivo`, `Patrimonio`, `Ingresos`, `Gastos`), búsqueda AJAX, edición y desactivación.
3. **Comprobantes contables (`comprobantes`)**: número, fecha, concepto, cuentas, importes Debe y Haber, confirmación con cuadre `Debe == Haber` en servidor y anulación controlada.
4. **Libros contables (`libros`)**: libro diario (filtro por periodo) y libro mayor (movimientos y saldo acumulado por cuenta).
5. **Cuentas por cobrar y pagar (`cartera`)**: clientes, proveedores, cuentas por cobrar/pagar, vencimientos, registro de cobros/pagos y estados.
6. **Reportes (`reportes`)**: 5 pantallas visuales con tablas, filtros y gráficos Chart.js (balance general, estado de resultados, resumen de ingresos y gastos, reporte de comprobantes y movimientos por cuenta) calculados desde las operaciones registradas.
7. **Operaciones (`operaciones`)**: inventario con lotes **PEPS/FEFO** y Kardex valorado (alertas de bajo stock/vencimiento, ajustes y mermas contabilizadas), compras a proveedores y punto de venta (**POS**) con generación automática de comprobantes cuadrados (`IVA 13%`, `IT 3%`, `CMV` exacto PEPS) y cuentas en cartera (`CxC`/`CxP`).

---

## 2. Stack y versiones fijas

Todas las dependencias de frontend residen localmente en `static/vendor/` (sin depender de internet en demostración). Ver el detalle completo en [`docs/VERSIONES.md`](docs/VERSIONES.md).

- **Lenguaje:** Python 3.12 (compatible con 3.10–3.13; CI corre `3.12`)
- **Framework:** Django `5.2.20` (plantillas Django, ORM, autenticación)
- **Base de datos:** PostgreSQL `18` *(por confirmar con el docente en P-06 vs. MySQL; sin usar campos exclusivos de PostgreSQL)*
- **Driver y entorno:** `psycopg[binary]==3.3.9`, `django-environ==0.14.0`
- **Calidad y pruebas:** `ruff==0.17.6`, `coverage==7.16.2`
- **Frontend local:** Bootstrap `5.3.8`, Bootstrap Icons `1.11.4`, jQuery `3.7.1`, DataTables `2.3.8` (con estilo Bootstrap 5 y `es-ES.json`), Chart.js `4.6.2`

---

## 3. Requisitos previos

- **Git** instalado.
- **Python 3.12** (o 3.10–3.13) con módulo `venv`.
- **Docker + Docker Compose** (recomendado) **o** **PostgreSQL 18** instalado localmente.

---

## 4. Instalación paso a paso

### 4.1 Clonar y crear entorno virtual

**Linux / macOS:**

```bash
git clone https://github.com/Chanka-Dev/zentra.git
cd zentra
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements-dev.txt
```

**Windows (PowerShell):**

```powershell
git clone https://github.com/Chanka-Dev/zentra.git
cd zentra
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements-dev.txt
```

### 4.2 Configurar `.env`

Copiar la plantilla de entorno (nunca subir `.env` al repositorio):

```bash
cp .env.example .env      # En Windows: copy .env.example .env
```

Generar una clave local segura para `DJANGO_SECRET_KEY` (opcional en desarrollo, obligatorio cambiarla) y verificar `DB_*`.

### 4.3 Base de datos (Docker o PostgreSQL local)

**Opción A — Docker Compose (recomendado):**

```bash
docker compose up -d
```

> Si ya tienes otro PostgreSQL escuchando en el puerto `5432`, define `DB_PORT=5434` (u otro puerto libre) tanto al levantar Docker (`DB_PORT=5434 docker compose up -d`) como en tu archivo `.env`.

**Opción B — PostgreSQL 18 instalado en local (sin Docker):**

Ejecutar como superusuario `postgres` en `psql`:

```sql
CREATE USER contable WITH PASSWORD 'contable' CREATEDB;
CREATE DATABASE contable OWNER contable;
```

> El permiso `CREATEDB` es indispensable para que Django pueda crear y destruir la base de pruebas durante `python manage.py test`.

### 4.4 Migraciones, superusuario y servidor

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver 127.0.0.1:8000
```

Abrir `http://127.0.0.1:8000/` en el navegador, iniciar sesión con el superusuario creado y comprobar el dashboard de **Contable**.

### 4.5 Pruebas y revisión de estilo

```bash
ruff check .
python manage.py makemigrations --check --dry-run
python manage.py test
```

### 4.6 Entorno de demostración con datos de prueba (`P-15` / `P-16`)

Para levantar la demostración completa desde cero (caso contable `J-05` con 25 comprobantes cuadrados, cartera de prueba y flujo de operaciones PEPS/Compras/POS):

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py cargar_datos_contables_prueba
python manage.py cargar_datos_cartera_prueba
python manage.py cargar_datos_operaciones_prueba
```

También está disponible el volcado SQL listo para restaurar en `docs/dump_contable_v1.0.sql` (sin sesiones activas):

```bash
psql -U contable -d contable -h localhost -p 5434 -f docs/dump_contable_v1.0.sql
```

Si se despliega detrás de Nginx bajo una subruta (por ejemplo `/contable`), configurar en `.env`:

```env
DEBUG=False
ALLOWED_HOSTS=181.188.171.38,localhost,127.0.0.1
FORCE_SCRIPT_NAME=/contable
USE_X_FORWARDED_HOST=True
CSRF_TRUSTED_ORIGINS=http://181.188.171.38,http://localhost,http://127.0.0.1
SESSION_COOKIE_SECURE=False
CSRF_COOKIE_SECURE=False
```

Recolectar los archivos estáticos e iniciar el servidor WSGI (`gunicorn config.wsgi:application --bind 127.0.0.1:8010`) junto con la plantilla Nginx de `deploy/nginx-contable.conf`:

```bash
python manage.py collectstatic --noinput
```

*(En entornos con HTTPS habilitar `SESSION_COOKIE_SECURE=True` y `CSRF_COOKIE_SECURE=True`.)*

---

## 5. Estructura del proyecto

```text
contable/
├── manage.py
├── config/                  # settings, urls, wsgi, asgi
├── core/                    # M1: Usuario personalizado, login, dashboard, datatables.py, middleware
├── cuentas/                 # M2: Plan de cuentas
├── comprobantes/            # M3: Comprobantes contables
├── libros/                  # M4: Libro diario y libro mayor
├── cartera/                 # M5: Clientes, proveedores, cobros y pagos
├── reportes/                # M6: Reportes (5 pantallas + APIs JSON + Chart.js)
├── operaciones/             # Complementario: Inventario PEPS/Kardex, Compras y POS
├── templates/               # base.html, core/, y subcarpetas por módulo
├── static/
│   ├── css/contable.css
│   ├── js/contable.js       # Helper global window.Contable (AJAX/CSRF, moneda, DataTables)
│   ├── js/modulos/          # Un archivo JS por módulo (cuentas.js, comprobantes.js, ...)
│   └── vendor/              # Librerías locales (versionadas en Git)
├── docs/                    # requerimientos/, diagramas/, manual/, actas/, VERSIONES.md
├── .github/                 # workflows/ci.yml, pull_request_template.md, ISSUE_TEMPLATE/, CODEOWNERS
├── docker-compose.yml
├── requirements.txt
├── requirements-dev.txt
├── pyproject.toml           # Configuración de ruff
├── .editorconfig
└── .env.example
```

**Reglas de aislamiento para evitar conflictos en Git:**
- Cada módulo trabaja únicamente dentro de su propia app, en `templates/<app>/` y en `static/js/modulos/<app>.js`.
- Las rutas de cada app (`<app>/urls.py` con `app_name`) ya están incluidas en `config/urls.py` (`/cuentas/`, `/comprobantes/`, `/libros/`, `/cartera/`, `/reportes/`).
- Los archivos compartidos (`templates/base.html`, `static/js/contable.js`, `static/css/contable.css`, `core/`) solo se modifican previo aviso y en PR pequeños.

---

## 6. Flujo de trabajo y reglas del equipo

1. **Prohibido hacer push directo a `main`.** Trabajar siempre en una rama por issue: `feature/<nro>-descripcion`, `fix/<nro>-descripcion`, `docs/<nro>-descripcion`.
2. **Todo cambio entra por Pull Request** enlazado al issue (`Closes #<nro>`), con CI (`tests`) en verde, 1 aprobación y conversaciones resueltas. Solo merge **Squash**.
3. Antes de pedir revisión: actualizar la rama con `main` (`git pull origin main`), resolver conflictos y ejecutar `ruff check .` y `python manage.py test`.
4. Prefijos de commit: `feat:`, `fix:`, `docs:`, `refactor:`, `test:`, `chore:`.
5. Nunca subir `.env`, contraseñas, `.venv/` ni `__pycache__/`.
6. Subir todas las migraciones al repo; **no editar migraciones ya integradas en `main`**; avisar antes de cambiar modelos compartidos.
7. Todo trabajo tiene un issue asignado y criterio de terminado. Si algo bloquea más de medio día, avisar en el issue.
8. Revisión diaria de PR cada noche.

---

## 7. Convenciones técnicas obligatorias

- **Dinero:** siempre `DecimalField(max_digits=14, decimal_places=2)`. Nunca `float`. En JavaScript la suma de Debe y Haber se calcula en centavos (`Math.round(valor * 100)`) solo como ayuda visual; la validación definitiva ocurre en el servidor.
- **Atomicidad:** guardar cada comprobante junto con sus líneas dentro de `transaction.atomic()`.
- **Anular, no borrar:** los comprobantes se anulan y las cuentas se desactivan; no se eliminan registros contables.
- **JSON de respuesta (endpoints no DataTables):**
  - Éxito: `{"ok": true, "data": ..., "mensaje": ""}` (HTTP `200` o `201`).
  - Error: `{"ok": false, "errores": {"campo": ["texto"]}, "mensaje": "texto"}` (HTTP `400` o `422`).
- **Tablas:** DataTables en modo servidor usando `Contable.tabla(...)` en JS y `respuesta_datatable(...)` en Python.
- **JS por módulo:** un único archivo `static/js/modulos/<app>.js` cargado en el bloque `extra_js`; sin `<script>` en línea dentro de las plantillas (CSP estricto).
- **Nombres e idioma:** modelos y campos en español sin tildes (`Cuenta`, `Comprobante`, `fecha_operacion`); textos visibles en español con tildes; moneda en Bs con formato `1.234,56` (`Contable.moneda` en JS).
- **Permisos:** toda vista privada protegida con `LoginRequiredMixin` o `@login_required`.

### AJAX, CSRF, alertas y toasts

- `Contable.ajax(opciones)` devuelve el `jqXHR` de jQuery. `Contable.enviarJSON(url, datos, metodo, opciones)` envía JSON, usa `POST` por defecto y acepta opciones adicionales como cuarto argumento.
- El token CSRF se lee primero de `<meta name="csrf-token">` y, si no está disponible, de la cookie `csrftoken`. `X-CSRFToken` solo se agrega a solicitudes `POST`, `PUT`, `PATCH` o `DELETE` del mismo origen; nunca se envía en solicitudes `crossDomain`.
- `boton` acepta un selector, un elemento jQuery o un elemento DOM. El helper deshabilita el botón al iniciar la petición y restaura su estado anterior al finalizar, tanto si tiene éxito como si falla.
- `destinoAlerta` indica dónde mostrar los errores inline de AJAX; si se omite, se usa `#contable-alertas`. `alertaBloqueante` es `true` por defecto; al pasar `false`, la alerta inline puede cerrarse.
- Regla de visualización: los errores `400`/`422` se muestran como alerta inline; los errores generales y los errores de servidor o red aparecen en un toast de error persistente hasta el cierre manual. Los toasts de éxito, información y advertencia se cierran a los 5 segundos.
- `omitirAlertaValidacion: true` evita el aviso genérico inline de errores `400`/`422` para que la llamada muestre sus propios errores por campo.
- `Contable.alertaInline(tipo, texto, { destino, bloqueante, titulo })` crea una alerta inline; `titulo` es opcional. `Contable.mensaje` es un alias compatible. El destino predeterminado es `#contable-alertas`; las alertas son bloqueantes y no descartables, salvo que se indique `bloqueante: false`.
- `Contable.toast(tipo, texto)` crea un toast con texto e ícono local de Bootstrap Icons. Los tipos `success`, `info` y `warning` se cierran a los 5000 ms; `error` (o `danger`) permanece hasta que se cierre manualmente.

Ejemplo compatible con los endpoints de creación y edición de usuarios (`POST /usuarios/crear/` y `POST /usuarios/<id>/editar/`):

```javascript
const url = usuarioId
  ? "/usuarios/" + usuarioId + "/editar/"
  : document.querySelector("#tabla-usuarios").dataset.urlCrear;

window.Contable.enviarJSON(url, datos, "POST", {
  destinoAlerta: "#contable-alertas",
  omitirAlertaValidacion: true,
  boton: "#btn-guardar-usuario",
})
  .done(function (respuesta) {
    window.Contable.toast("success", respuesta.mensaje);
  })
  .fail(function (xhr) {
    if (![400, 422].includes(xhr.status)) {
      return;
    }

    const respuesta = xhr.responseJSON || {};
    const errores = respuesta.errores || {};
    if (Object.keys(errores).length === 0) {
      window.Contable.mensaje(
        "danger",
        respuesta.mensaje || "Revisa los datos ingresados.",
        { destino: "#contable-alertas" }
      );
      return;
    }

    Object.keys(errores).forEach(function (campo) {
      const $formulario = $("#form-usuario");
      $formulario.find("[name]").filter(function () {
        return this.name === campo;
      }).addClass("is-invalid");
      $formulario.find("[data-error-for]").filter(function () {
        return this.getAttribute("data-error-for") === campo;
      }).text(errores[campo].join(" "));
    });
  });
```

---

## 8. Decisiones confirmadas (`P-06`)

- [x] **Base de datos:** PostgreSQL `18` (sin usar tipos exclusivos para mantener portabilidad).
- [x] **Frontend:** Bootstrap `5.3.8`, jQuery `3.7.1`, DataTables `2.3.8` y Chart.js `4.6.2` servidos localmente en `static/vendor/`.
- [x] **Entrega y despliegue:** repositorio GitHub (`Chanka-Dev/zentra`, tag `v1.0.1`), volcado de BD en `docs/dump_contable_v1.0.sql` y demo en vivo en `http://181.188.171.38/contable`.
- [x] **Defensa individual:** lunes 21 de diciembre de 2026.

## 9. Checklist de los 8 entregables (`P-16` / `J-12`)

Ver el detalle completo con enlaces verificados en [`docs/ENTREGA-8-ENTREGABLES-CHECKLIST.md`](docs/ENTREGA-8-ENTREGABLES-CHECKLIST.md).

| # | Entregable | Ubicación / Evidencia | Estado |
|---|---|---|---|
| 1 | Documento de requerimientos funcionales | `docs/requerimientos/J-03-requerimientos-funcionales.pdf` | Listo |
| 2 | Prototipo de interfaces (navegable) | Evidencias en rama `mockups-cris`, `docs/[C-03] ...pdf` y `docs/qa/capturas/K-12/` | Listo |
| 3 | Diagrama de base de datos | `docs/diagramas/DiagramaClases.png` | Listo |
| 4 | Código fuente | Repositorio `Chanka-Dev/zentra` (tag `v1.0.1`) | Listo |
| 5 | Sistema web funcional | `http://181.188.171.38/contable` (M1–M6 + Operaciones, fixes QA aplicados) | Listo |
| 6 | Base de datos con datos de prueba | `docs/dump_contable_v1.0.sql` + 3 comandos semilla | Listo |
| 7 | Manual básico de usuario | `docs/manual/J-09-manual-usuario.md` + 16 capturas en `docs/manual/capturas/` | Listo |
| 8 | Presentación y demostración | Plantilla `C-07`, guía `P-20`, guía `K-14` *(externo: `J-10`/`J-11`)* | Parcial |
