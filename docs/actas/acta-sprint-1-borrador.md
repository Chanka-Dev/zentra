# Borrador de Acta – Revisión y Retrospectiva Sprint 1 (Zentra / Contable)

> **Documento histórico supersedido.** La versión consolidada es
> [`acta-sprint-1-final.md`](acta-sprint-1-final.md); este borrador se conserva como
> antecedente de la revisión inicial y no debe usarse como acta vigente.

- **Fecha:** 9 de diciembre de 2026
- **Sprint:** Sprint 1 — Fundamentos (3 al 9 de diciembre de 2026)
- **Facilitador:** Pedro Antonio López Chumacero (Líder / Scrum Master)
- **Repositorio:** `https://github.com/Chanka-Dev/zentra`

---

## 1. Estado del Sprint 1 tras la sesión de revisión e integración (9 dic 2026)

- **Integrado en `main` por PR:**
  - `P-03` (`8aaa27c`): `README.md`, `.gitignore`, plantillas de PR/issues y reglas del equipo.
  - `P-08` (**PR #1**): proyecto base Django 5.2 + 6 apps + `static/vendor/` locales + CI PostgreSQL + `auto-pr.yml`.
  - `K-01..K-03` (**PR #3**): selección de Figma y mockups de Módulos 1 y 2 (`docs/mockups-cris`).
  - `A-01` (**PR #4**): plantilla base responsive (`base.html`, `static/logo.jpeg`, `contable.css`, `core/tests.py`).
- **PRs abiertos con revisión `REQUEST_CHANGES` publicada:**
  - `C-04` (**PR #7**, Cecilia): tokens y tema Bootstrap 5.3 (`zentra-theme.css`). Falta actualizar contra `main`, mover de `assets/css/` a `static/css/` y enlazar en `templates/base.html`.
  - `F-04` (**PR #5**, Fabricio): modelo `PlanCuenta` y semilla. Falla CI por basarse en otro esqueleto Django (`inventario/`, `settings.py` incompatible, sin `core.Usuario`); debe recrear rama limpia desde `main`.
  - `F-03` (**PR #6**, Fabricio): `DiagramaClases.png`. Arrastra los commits del PR #5 y falla CI; debe enviarse en rama limpia desde `main` dentro de `docs/diagramas/`.
- **En Revisión / Integración de Pedro:** `P-19` (esta acta) y `P-10` (login jQuery, usuarios y roles).
- **Pendientes en tablero al 9 dic:** `P-06`, `P-07`, `P-09`, `C-03`, `F-02`, `J-02` (PR #2 sigue cerrado sin merge), `J-03`, `J-04|S1`, `K-04..K-07`, `S-01|S1`, `S-02|S1`.

---

## 2. Auditoría técnica de ramas y Pull Requests (`P-17` / `P-18`)

1. **`chore/proyecto-base` (Pedro — `P-08`, PR #1 mergeado):**
   - Proyecto base Django + 6 apps + `static/vendor/` locales + CI PostgreSQL + `auto-pr.yml`.

2. **`docs/mockups-cris` (Cristian — `K-01..K-03`, PR #3 mergeado):**
   - Rama corregida desde `main` con prototipos de Módulos 1 y 2 + Figma.
   - **Siguiente paso:** mover/subir los mockups faltantes (`K-04` a `K-07`) dentro de `docs/mockups/`.

3. **`feature/a-01-plantilla-base` (Andy — `A-01`, PR #4 mergeado):**
   - Plantilla responsive con sidebar por rol, `data-dt-lang` y pruebas en `core/tests.py`.
   - **Siguiente paso:** coordinar integración de `static/css/contable.css` con `zentra-theme.css` (`C-04`) y avanzar `A-02` y `A-03`.

4. **`feat/c04-zentra-theme` (Cecilia — `C-04`, PR #7 con cambios solicitados):**
   - Tema CSS de 565 líneas listo en diseño; solo requiere moverse a `static/css/zentra-theme.css`, actualizar rama desde `main` y enlazarse en `base.html`.

5. **`feature/f-04-plan-cuentas` y `docs/f-03-diagrama-clases` (Fabricio — PR #5 y PR #6 con cambios solicitados):**
   - Ambas ramas fallan CI porque arrancaron antes de `P-08` con estructura incompatible.
   - **Pasos dejados en los PRs:** separar `F-03` (`docs/diagramas/DiagramaClases.png`) y `F-04` (`cuentas/models.py` heredando de `core.models.ModeloBase`, migraciones y tests) en ramas limpias desde `main`.

6. **`jhoellimber789-cloud-patch-1` (Jhoel — `J-02`):**
   - Contiene plantillas en `docs/` (`actas/`, `manuales/`, `requerimientos/`), pero su PR #2 fue cerrado sin merge. Falta reabrirlo o subir rama limpia desde `main`, además de `J-03` y `J-04|S1`.

7. **`feature/p-10-login-usuarios-roles` (Pedro — `P-10`):**
   - Implementa mixins/decorador de roles, formularios y vistas JSON de administración de usuarios, validación jQuery en `login.html` y pruebas unitarias.

---

## 3. Acuerdos para el arranque del Sprint 2 (10–16 dic 2026)

1. Todo trabajo nuevo debe partir desde `main` actualizado usando prefijos `feature/*`, `fix/*`, `docs/*` o `chore/*`. El flujo `.github/workflows/auto-pr.yml` abrirá un Draft PR automáticamente ante cada `push`.
2. Prioridad de desbloqueo inmediato:
   - Corregir PR #6 (`F-03`) y PR #5 (`F-04`) sobre `main` → integrar PR #7 (`C-04`) con `A-01` → subir `J-02` + `J-03` para aprobar `P-09` y destrabar `F-05` y `P-11`.
3. **Pendiente con el docente (`P-06`):** confirmar oficialmente uso de PostgreSQL vs. MySQL, obligatoriedad de jQuery, formato final y fecha exacta de defensa.
