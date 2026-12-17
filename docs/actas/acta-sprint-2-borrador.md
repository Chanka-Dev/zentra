# Acta de Cierre – Revisión y Retrospectiva Sprint 2 (`P-19 | S2` / `S-02 | S2`)

- **Proyecto:** Zentra / Contable — Sistema Web de Gestión Contable (Diseño Web II, UPDS)
- **Sprint evaluado:** Sprint 2 — Módulos 1 a 5 (10 al 16 de diciembre de 2026)
- **Fecha de cierre:** 16 de diciembre de 2026
- **Scrum Master / Líder:** Pedro Antonio López Chumacero
- **Repositorio:** `https://github.com/Chanka-Dev/zentra`
- **Entorno de demostración:** `http://181.188.171.38/contable`

---

## 1. Entregables cerrados e integrados en `main` durante el Sprint 2

- **Liderazgo, backend core, despliegue y QA (Pedro):**
  - `P-11` y `P-12` (**PR #21**): modelos `Comprobante` y `ComprobanteLinea`, numeración, validación servidor `Debe == Haber`, confirmación/anulación en `transaction.atomic()` y pruebas automáticas.
  - `P-15` (**PR #34**, adelantada): soporte de subruta (`/contable`), Nginx, servicio Gunicorn (`systemd`) y despliegue del entorno de demostración poblado con los datos del caso contable J-05.
  - `P-17 | S2`, `P-18 | S2`, `P-19 | S2`, `S-01 | S2`, `S-02 | S2`: revisión e integración continua de PRs (#15 a #36), soporte/desbloqueos y cierre del Sprint 2.
- **Frontend (Andy):**
  - `A-02` (**PR #15**) y `A-03` (**PR #16**): componente reutilizable DataTables y helper AJAX/CSRF/toasts.
  - `A-04` (**PR #20**): Dashboard principal con KPIs y gráfico real.
  - `A-05` (**PR #23**): interfaz de Plan de cuentas con modales y búsqueda AJAX.
  - `A-06` (**PR #33**): interfaz completa de Comprobantes contables con líneas dinámicas y cuadre en vivo.
- **Backend y entrevista (Rene Fabricio):**
  - `F-02` y `F-05` (**PR #22**): consolidado de dudas y CRUD/búsqueda JSON de Plan de cuentas.
  - `F-06` (**PR #31**): backend JSON de Libro diario con filtro por periodo.
  - `F-08` (**PR #32**, adelantada): modelos `Cliente`/`Proveedor` en `cartera` y comando `cargar_datos_contables_prueba` (25 comprobantes cuadrados J-05).
  - `F-07` (**PR #35**, adelantada): backend JSON de Libro mayor con movimientos y saldo acumulado por cuenta.
  - `F-09` (**PR #36**, adelantada): backend JSON de Balance general y Estado de resultados.
- **Documentación y QA base (Jhoel):**
  - `J-03` (**PR #25**), `J-04 | S1` (**PR #29**), `J-05` (**PR #26**), `J-06` (**PR #27**), `J-07` (**PR #30**) y `J-08` (**PR #28**): requerimientos funcionales, caso contable Excel de 25 comprobantes, CRUD de información de empresa, matriz de pruebas QA e índice del manual.

---

## 2. Pendientes y riesgos al cierre del Sprint 2 (16 dic 2026)

| ID | Responsable | Estado al cierre del 16 dic | Acción / Riesgo |
|---|---|---|---|
| `C-05` | Cecilia | Rezagada (venció 13 dic tras prórroga) | Sin commits recientes; priorizar junto con `C-06` y `C-07` (17 dic). |
| `K-08` | Cristian | En Revisión sin PR (venció 10 dic) | Faltan evidencias/observaciones en repositorio. |
| `K-09` | Cristian | En Revisión sin PR (venció 12 dic) | Sin código de CRUD Clientes/Proveedores en repositorio. |
| `K-10` | Cristian | En Revisión con prórroga al **18 dic** | Prórroga formal aprobada del 16 al 18 dic; si no hay código al 18 dic, el líder/equipo reasigna o rescata. |
| `J-04 \| S2` | Jhoel | En Revisión sin acta Sprint 2 (vence 16 dic) | Subir consolidación final del acta de Sprint 2 en `docs/actas/`. |

---

## 3. Replanificación de Sprint 3 y prioridades inmediatas

Dado que la defensa del módulo se adelantó al **21 de diciembre de 2026**, el **Sprint 3** se ejecuta del **17 al 21 de diciembre**:

1. **17 de diciembre:** `A-07` (interfaz de Libro diario y mayor — ya desbloqueada con `F-06` y `F-07`), `C-06` (estilos/impresión de reportes) y `C-07` (plantilla de presentación).
2. **18 de diciembre:** `P-13` (reportes simples de comprobantes y movimientos), `P-14` (integración general de menú, URLs y permisos) y cierre límite de la prórroga `K-10`.
3. **19 de diciembre (congelamiento funcional):** `A-08` (interfaz de Reportes con Chart.js — ya desbloqueada con `F-09`), `C-08`, `C-09`, `J-09`, `J-10`, `K-11`, `K-12`.
4. **20–21 de diciembre:** ajustes finales, regresión (`K-13`), paquete de 8 entregables (`J-12`), cierre `v1.0` (`P-16`) y defensa (`P-20`, `S-03`).
