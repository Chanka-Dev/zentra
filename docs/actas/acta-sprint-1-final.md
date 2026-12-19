# Acta Final – Revisión y Retrospectiva Sprint 1 (`S-02 | S1`)

- **Proyecto:** Zentra / Contable — Sistema Web de Gestión Contable (Diseño Web II, UPDS)
- **Sprint evaluado:** Sprint 1 — Fundamentos (3 al 9 de diciembre de 2026)
- **Fecha de cierre y consolidación:** 10 de diciembre de 2026
- **Scrum Master / Líder:** Pedro Antonio López Chumacero
- **Repositorio:** `https://github.com/Chanka-Dev/zentra`

---

## 1. Entregables cerrados e integrados en `main`

- **Gestión, repositorio y base técnica (Pedro):**
  - `P-01`..`P-05`: repositorio, protección de `main`, plantillas/README (`P-03`), tablero Paddock con 3 sprints (`P-04`) y organización de roles (`P-05`).
  - `P-06`, `P-07`, `P-09`: confirmaciones con docente, entrega Actividad 1 y revisión de diagrama BD.
  - `P-08` (**PR #1**): proyecto base Django 5.2 + 6 apps + estáticos locales + CI PostgreSQL + `auto-pr.yml`.
  - `P-10` (**PR #9**): autenticación, validación jQuery en login, roles (`admin`, `contador`, `consulta`) y CRUD JSON de usuarios.
  - `P-17..P-19 | S1` (**PR #8**) y `S-01 | S1`, `S-02 | S1`: dailies, soporte, revisión continua de PRs y cierre de acta.
- **Diseño e identidad (Cecilia):**
  - `C-01`, `C-02`, `C-03` (**PR #10**): logotipo, guía de estilos v1 y revisión visual M1–M2.
  - `C-04` (**PR #7**): tema `zentra-theme.css` integrado en `static/css/` y `templates/base.html`.
- **Frontend (Andy):**
  - `A-01` (**PR #4**): plantilla base responsive con sidebar por rol, `contable.css` y pruebas.
  - *(Arranque Sprint 2)* `A-02` (**PR #15**) y `A-03` (**PR #16**): componente reutilizable DataTables (`templates/components/datatable.html`) y helper AJAX/CSRF/toasts en `static/js/contable.js` + documentación en `README.md`.
- **Backend y entrevista (Rene Fabricio):**
  - `F-01`: consolidado de entrevista al cliente.
  - `F-03` (**PR #12**): diagrama de base de datos en `docs/diagramas/DiagramaClases.png`.
  - `F-04` (**PR #13**): modelo `PlanCuenta` (`ModeloBase`) y migración semilla `0002_seed_plan_cuentas` con pruebas en `cuentas/tests.py`.
- **Prototipado UX/UI (Cristian):**
  - `K-01..K-03` (**PR #3**) y `K-04`, `K-05` (**PR #11**): Figma compartido y mockups de Módulos 1 al 4 (Inicio, Plan de Cuentas, Comprobantes, Libro Diario y Mayor).
- **Documentación (Jhoel):**
  - `J-01` y `J-02` (**PR #14**): documento de Actividad 1 y plantillas en `docs/` (`actas/`, `manual/`, `requerimientos/`).

---

## 2. Pendientes arrastrados a Sprint 2 (con seguimiento activo)

| ID | Responsable | Estado al 10 dic | Observación |
|---|---|---|---|
| `F-02` | Rene Fabricio | Por Hacer (vencía 6 dic) | Consolidado de dudas / segunda consulta al cliente. |
| `J-03` | Jhoel | En Proceso (vencía 8 dic) | Documento de requerimientos funcionales; rama `docs/jhoel-avances` abierta aún sin commits. |
| `J-04 \| S1` | Jhoel | Por Hacer (vencía 9 dic) | Registro formal de acta de Sprint 1 en repositorio. |
| `K-06` | Cristian | Por Hacer (vencía 8 dic) | Mockups del Módulo 5 (Clientes, proveedores y cartera). |
| `K-07` | Cristian | Por Hacer (vencía 9 dic) | Mockups de Reportes y prototipo navegable completo. |

---

## 3. Retrospectiva del Sprint 1

### Qué funcionó bien
- Protección de `main` + CI automático (`ruff check .`, `makemigrations --check` y `manage.py test`) evitaron que código incompatible rompiera la rama principal.
- `auto-pr.yml` agilizó la creación de Draft PRs desde cualquier push a ramas de trabajo.
- El equipo frontend (`A-01`, `A-02`, `A-03`) y diseño (`C-01..C-04`) completaron la base compartida para que el resto trabaje en paralelo sin conflictos.

### Qué mejorar en Sprint 2
1. **Partir siempre desde `main` actualizado** (`git checkout main && git pull`) antes de crear cada rama nueva, para no arrastrar estructuras incompatibles ni archivos ajenos.
2. **Subir entregables documentales dentro de su fecha límite** sin esperar a la revisión nocturna, respetando las carpetas definidas en `docs/`.
3. **Respetar las reglas del tablero Paddock:** los colaboradores actualizan el estado de sus tareas hasta *Revisión de Código*; el cierre a *Completado* y ajustes de fechas límite corresponden únicamente al Scrum Master / Propietario.

## 4. Trazabilidad de J-04 | S1 (actualización al 14 de diciembre de 2026)

La tarjeta **J-04 | S1** corresponde al registro de la revisión y retrospectiva de Sprint 1 contenido en esta acta. La tabla de la sección 2 conserva el estado histórico al 10 de diciembre; no representa el estado actual de la tarea. Al 14 de diciembre, Paddock muestra J-04 | S1 en **Revisión de Código**, pendiente de aprobación para su cierre. Este archivo es la ubicación del acta; no se crea una copia separada para J-04.

### Seguimiento posterior

El **PR #29** que enlaza esta acta con la entrega `J-04 | S1` fue integrado en `main` el 14/12/2026. Esto confirma la integración del documento en el repositorio; no implica por sí solo que se haya actualizado el estado de la tarjeta en Paddock.
