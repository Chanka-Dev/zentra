# P-20 — Guía de defensa de Pedro y coordinación del ensayo grupal (`S-03`)

- **Proyecto:** Zentra / Contable — Sistema Web de Gestión Contable (Diseño Web II, UPDS)
- **Versión de cierre:** `v1.0` (20 de diciembre de 2026)
- **Defensa:** lunes 21 de diciembre de 2026
- **Entorno en vivo:** `http://181.188.171.38/contable`
- **Repositorio:** `https://github.com/Chanka-Dev/zentra`

---

## 1. Código desarrollado por Pedro (para defensa individual)

| Área | Archivos clave | Qué explicar en la defensa |
|---|---|---|
| Autenticación, roles y seguridad (`core`) | `core/models.py`, `core/mixins.py`, `core/middleware.py`, `config/settings.py` | Modelo `Usuario` con roles (`admin`, `contador`, `consulta`), `RolRequeridoMixin` y decorador `@rol_requerido`, cabeceras `Content-Security-Policy` sin scripts en línea y `FORCE_SCRIPT_NAME=/contable`. |
| Comprobantes contables (`comprobantes`) | `comprobantes/models.py`, `comprobantes/services.py`, `comprobantes/tests.py` | Partida doble con `DecimalField(max_digits=14, decimal_places=2)`, numeración correlativa segura con `select_for_update()`, `transaction.atomic()`, validación estricta `Debe == Haber` en servidor y anulación sin borrado físico. |
| APIs de reportes (`reportes`) | `reportes/views.py`, `reportes/urls.py` | Endpoints JSON de comprobantes, movimientos por cuenta y resumen de ingresos y gastos (`P-13`) calculados exclusivamente desde comprobantes confirmados. |
| Integración general (`core`, `templates/base.html`) | `config/urls.py`, `templates/base.html`, `core/tests.py` | Menú lateral dinámico por rol, aislamiento de apps Django y pruebas de permisos (`P-14`). |
| Cartera (`cartera`, rescate `K-09` / `K-10`) | `cartera/models.py`, `cartera/services.py`, `cartera/views.py` | CRUD de clientes y proveedores, cuentas por cobrar/pagar con `CheckConstraint` de consistencia, abonos parciales/totales con bloqueo de fila y anulación controlada. |
| Operaciones (`operaciones`) | `operaciones/models.py`, `operaciones/services.py`, `operaciones/views.py`, `static/js/modulos/{inventario,compras,pos}.js` | Control de lotes **PEPS/FEFO**, Kardex valorado, mermas contabilizadas (`6.5.1`), compras al costo neto (87%/13%) y POS con recálculo en servidor, descuento PEPS exacto, IVA/IT/CMV y creación automática de `CxC`/`CxP`. |
| Despliegue y cierre (`P-15`, `P-16`) | `deploy/nginx-contable.conf`, `docs/dump_contable_v1.0.sql`, `README.md` | Gunicorn + Nginx bajo `/contable`, PostgreSQL 18 en Docker, 3 comandos semilla idempotentes y tag `v1.0`. |

---

## 2. Guion rápido de demostración en vivo (5 pasos)

1. **Acceso y seguridad (`M1`)**: iniciar sesión en `/contable/login/`, mostrar el dashboard, el menú lateral por rol y la vista de **Usuarios y permisos**.
2. **Plan de cuentas y comprobantes (`M2`–`M3`)**: abrir el plan de cuentas, intentar guardar un comprobante descuadrado (rechazado por servidor) y mostrar uno confirmado con `Debe == Haber`.
3. **Flujo operativo completo (`Operaciones` → `Contabilidad` → `Cartera`)**:
   - Mostrar **Inventario y Kardex** (lotes PEPS, alertas de vencimiento y valorización).
   - Registrar una **Compra** o una **Venta POS** a crédito con factura y abrir inmediatamente el **comprobante automático generado** y la **cuenta por cobrar/pagar** creada en **Cartera**.
4. **Libros contables (`M4`)**: consultar **Libro diario** y **Libro mayor** verificando que reflejan las operaciones recién registradas.
5. **Reportes (`M6`)**: abrir **Balance general**, **Estado de resultados** y **Resumen de ingresos y gastos** con sus gráficos Chart.js y filtros por fecha.

---

## 3. Notas de cierre del Sprint 3 (`P-19 | S3`)

- **Integrado en `main` (`v1.0`):** Módulos `M1`–`M6` completos + módulo complementario `Operaciones` (`PR #43`), interfaz visual de Reportes (`PR #44`), manual de usuario con 11 capturas (`PR #45`) y actas consolidadas (`PR #46`).
- **Calidad técnica:** `ruff check .` limpio, sin migraciones pendientes y suite automatizada Django en verde en local y en CI.
- **Pendientes del equipo antes de la defensa del 21/12:**
  - Jhoel: J-11 cuenta con el [guion grupal de demostración y preguntas](J-11-guion-demostracion-y-preguntas.md). Las diapositivas finales externas (`J-10`) y los datos de asistencia del acta `J-04 | S3` deben confirmarse por separado.
  - Cristian: concluir QA funcional (`K-11`), responsive (`K-12`) y regresión (`K-13`) sobre la versión final con Reportes.
  - Cecilia: pulido visual (`C-08`) y capturas faltantes de Reportes (`C-09`).
  - Andy: revisión responsive (`A-09`), limpieza JS y defensa (`A-10`).
  - Fabricio: correcciones finales y defensa (`F-10`).

---

## 4. Checklist del ensayo grupal (`S-03`)

- [ ] Cada integrante explica en 2–3 minutos el código que escribió (incluida una interacción jQuery/AJAX o JSON).
- [ ] Probar el flujo de demo completo sin errores de consola en el navegador.
- [ ] Verificar que la base de datos y las credenciales de demostración funcionen en el equipo que proyectará.
- [ ] Revisar las 3 preguntas más probables del docente:
  1. *¿Cómo garantizan que un comprobante nunca quede descuadrado?* (`transaction.atomic()` + validación `Decimal` en servidor + `CheckConstraint` en BD).
  2. *¿Dónde usan jQuery, AJAX y JSON?* (`window.Contable`, DataTables server-side, formularios modales, comprobantes dinámicos, POS y reportes Chart.js).
  3. *¿Cómo evitan inconsistencias entre inventario, cartera y contabilidad?* (Servicios transaccionales con `select_for_update()` que generan lote, Kardex, comprobante y `CuentaCartera` de forma atómica).
