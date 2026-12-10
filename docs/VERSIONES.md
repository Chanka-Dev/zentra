# Versiones Exactas del Proyecto Contable

Registro de las versiones exactas fijadas para el proyecto **Contable** (equipo Zentra — Diseño Web II, UPDS). No actualizar ninguna dependencia por cuenta propia sin acuerdo del equipo.

## Backend y Herramientas Python

| Pieza | Versión exacta | Archivo | Notas |
|---|---|---|---|
| Python (CI y recomendado) | `3.12` (soporta `3.10`–`3.13`) | `.github/workflows/ci.yml` | Host inicial validado con Python `3.10.12`; CI ejecuta `3.12` |
| Django | `5.2.20` | `requirements.txt` | Rama 5.2 LTS (`>=5.2,<5.3`) |
| psycopg (`psycopg[binary]`) | `3.3.9` | `requirements.txt` | Driver PostgreSQL 3 |
| django-environ | `0.14.0` | `requirements.txt` | Lectura de `.env` |
| ruff | `0.17.6` | `requirements-dev.txt` | Linter y formato en CI |
| coverage | `7.16.2` | `requirements-dev.txt` | Medición de cobertura de pruebas |
| PostgreSQL | `18` (`postgres:18`) | `docker-compose.yml` | Por confirmar con el docente vs. MySQL (`P-06`) |

## Frontend Local (`static/vendor/`, sin CDN)

| Librería | Versión exacta | Archivos locales |
|---|---|---|
| Bootstrap | `5.3.8` | `static/vendor/bootstrap/bootstrap.min.css`, `bootstrap.bundle.min.js` |
| Bootstrap Icons | `1.11.4` | `static/vendor/bootstrap-icons/bootstrap-icons.min.css`, `fonts/bootstrap-icons.woff2`, `fonts/bootstrap-icons.woff` |
| jQuery | `3.7.1` | `static/vendor/jquery/jquery-3.7.1.min.js` |
| DataTables + Bootstrap 5 | `2.3.8` | `static/vendor/datatables/dataTables.min.js`, `dataTables.bootstrap5.min.js`, `dataTables.bootstrap5.min.css` |
| DataTables i18n español | `2.3.8` (`es-ES.json`) | `static/vendor/datatables/es-ES.json` |
| Chart.js | `4.6.2` | `static/vendor/chartjs/chart.umd.min.js` |
