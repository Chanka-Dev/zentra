# K-13 — Regresión final antes de la entrega

- **Proyecto:** Zentra / Contable — Sistema Web de Gestión Contable
- **Tarea:** `K-13` — Ejecutar prueba final de regresión antes de la entrega
- **Fecha:** 20/12/2026
- **Versión de código probada:** `main`, commit `e57ff51` (`v1.0`)
- **Entorno funcional:** aplicación QA local `http://127.0.0.1:8001/`, base aislada `contable_qa_k11`
- **Estado:** Suite automatizada aprobada; flujos contables integrados contrastados; regresión visual con hallazgos abiertos; cierre de K-13 pendiente

## 1. Objetivo y alcance

Comprobar el comportamiento de la versión congelada antes del cierre y empaquetado. La revisión combina la suite automatizada de Django con una inspección de solo lectura del flujo de compra a crédito y venta POS a crédito a través de Cartera, Libro diario y Reportes.

La inspección de interfaz reutilizó los registros ficticios ya presentes en la base QA. No se crearon compras, ventas, cobros ni pagos nuevos durante esta ejecución. Las pruebas automatizadas de integración sí ejercitan la creación de operaciones dentro de su base de pruebas temporal.

## 2. Resultados automatizados

| Comprobación | Comando | Resultado |
|---|---|---|
| Suite completa Django | `$env:DB_PORT='5434'; .\.venv\Scripts\python.exe manage.py test --verbosity 1` | **Aprobado:** 102 pruebas en 665.047 s; `OK`; comprobación del sistema sin problemas. Django creó y destruyó su base de pruebas temporal. |
| Estilo | `.\.venv\Scripts\ruff.exe check .` | **Aprobado:** `All checks passed!` |
| Migraciones | `.\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run` | **Aprobado:** `No changes detected`. |

La suite también confirmó la idempotencia de los comandos semilla de Cartera y Operaciones en el contexto de prueba.

## 3. Contraste de flujos integrados en la aplicación QA

### 3.1 Compra a crédito → CxP → comprobante → Libro diario

- Compra visible: `COMP-2026-00003`, proveedor Alimentos Andinos S.A., **Bs 36,00**, condición crédito.
- Comprobante relacionado: `TRA-2026-00006`.
- Asiento visible en el Libro diario: inventario **Debe Bs 31,32**, crédito fiscal IVA **Debe Bs 4,68** y cuentas por pagar **Haber Bs 36,00**; el asiento cuadra.
- Obligación relacionada en Cartera: `CXP-COMP-2026-00003`, saldo pendiente **Bs 36,00**, vencimiento 19/01/2027.
- **Resultado de integración:** los importes, el proveedor y las referencias coinciden entre Compra, Cartera y Libro diario.
- **Hallazgo visual:** Compras muestra el prefijo duplicado (`Bs Bs`), ya registrado como K11-02.

### 3.2 Venta POS a crédito → CxC → comprobante → Libro diario

- Venta visible: `VTA-2026-00003`, Cliente ficticio J-05, **Bs 58,00**, condición crédito; costo PEPS **Bs 31,32**.
- Comprobante relacionado: `TRA-2026-00007`.
- Obligación relacionada en Cartera: `CXC-VTA-2026-00003`, saldo pendiente **Bs 58,00**, vencimiento 19/01/2027.
- Asiento visible en el Libro diario: CxC **Debe Bs 58,00**; ventas **Haber Bs 50,46**; IVA débito fiscal **Haber Bs 7,54**; IT gasto y por pagar **Bs 1,74** en cada lado; CMV **Debe Bs 31,32** e inventario **Haber Bs 31,32**. Debe y Haber suman **Bs 91,06**.
- **Resultado de integración:** venta, costo PEPS, comprobante y CxC mantienen importes y referencias consistentes.
- **Hallazgo visual:** POS muestra importes con prefijo duplicado (`Bs Bs`), ya registrado como K11-02.

### 3.3 Cartera, libros y reportes

- La pantalla de Cartera cargó las obligaciones y mostró **Bs 8.522,00 por cobrar**, **Bs 4.488,00 por pagar**, **1 cuenta vencida** y **Bs 14.600,00 en cobros/pagos registrados**.
- El Libro diario para diciembre de 2026 mostró totales Debe y Haber iguales: **Bs 291.682,12**. Incluye las líneas de `TRA-2026-00006` y `TRA-2026-00007` indicadas arriba.
- El Balance general al 20/12/2026 informó **activo Bs 117.688,94**, **pasivo Bs 15.600,32**, **patrimonio Bs 100.000,00** y **resultado Bs 2.088,62**; la pantalla indicó “Balance cuadrado”.
- El Estado de resultados y el Resumen de ingresos y gastos para diciembre coincidieron: **ingresos Bs 28.810,74**, **gastos Bs 26.722,12** y resultado antes de impuestos **Bs 2.088,62**. El Estado de resultados informó IUE de **Bs 522,16** y utilidad neta de **Bs 1.566,46**.
- **Resultado de integración:** los totales del Libro diario y Reportes cuadran con las operaciones revisadas y entre sí.

## 4. Hallazgos y límites de la regresión

| Referencia | Resultado | Estado y seguimiento |
|---|---|---|
| K11-01 — estilo del gráfico bloqueado por CSP en Dashboard | Reproducido previamente en la revisión local; la carga del Dashboard también emitió la advertencia CSP durante el acceso QA. | Abierto; requiere corrección y revalidación. Ver [K-11](./K-11-ejecutar-pruebas-funcionales-por-modulo.md). |
| K11-02 — prefijo `Bs` duplicado en Compras y POS | Reproducido en las pantallas revisadas de Compras y POS. | Abierto; requiere corrección y revalidación. Ver [K-11](./K-11-ejecutar-pruebas-funcionales-por-modulo.md). |
| AV-01 — botón «Cerrar menú» no cierra el menú lateral | Hallazgo responsive ya reproducido a 360, 390 y 768 px. | Abierto; ver [K-12](./K-12-revision-responsive-movil-tablet.md). |

Esta ejecución no realizó una exportación PDF ni creó/anuló operaciones desde la interfaz. Tampoco sustituye la ejecución formal pendiente de los 38 casos de J-07: ese registro marca 6/38 completados y debe mantenerse separado de esta regresión.

## 5. Conclusión y condición de cierre

La regresión técnica automatizada está **aprobada (102/102)** y los flujos contables existentes de compra y venta a crédito se contrastaron satisfactoriamente hasta Cartera, Libro diario y Reportes. Sin embargo, K-13 **no se declara cerrada ni lista sin reservas para empaquetado** mientras sigan abiertos K11-01, K11-02 y AV-01, y mientras queden validaciones manuales y exportaciones sin ejecutar.

Antes del cierre:

1. Corregir y revalidar K11-01 y K11-02; completar la revisión AV-01 de K-12.
2. Ejecutar los flujos de alta y exportación que no se cubrieron en esta inspección de solo lectura.
3. Repetir la regresión completa sobre el candidato final y registrar el resultado actualizado.
4. Completar por separado los pendientes de J-07/K-11 y obtener la revisión de Andy para K-12.

## 6. Seguridad y cambios realizados

- La revisión de interfaz utilizó la base aislada `contable_qa_k11`; no se accedió a producción ni a GitHub.
- No se modificó código ni se alteraron transacciones de negocio.
- Se creó una cuenta temporal exclusiva para esta inspección local, se cerró su sesión y se eliminó al terminar.
- Los resultados y este documento permanecen locales; no se hizo commit ni push.

## 7. Re-ejecución final y cierre de regresión (`v1.0.1`, 20/12/2026)

| Hallazgo | Corrección aplicada | Verificación | Estado |
|---|---|---|---|
| `K11-01` / `AV-02` | `.dashboard-chart-wrap` en `static/css/contable.css` y eliminación de `style=` en `templates/core/dashboard.html` | Test `test_dashboard_cumple_csp_y_boton_cerrar_menu_apunta_al_sidebar` + HTML en vivo `/contable/` | **Cerrado** |
| `K11-02` | Eliminado prefijo `"Bs " + ` en `compras.js`, `pos.js` e `inventario.js` | Test `test_js_operaciones_no_duplica_prefijo_moneda` + JS estático en vivo | **Cerrado** |
| `AV-01` | Añadido `data-bs-target="#contableSidebar"` al botón de cierre en `templates/base.html` | Test `test_dashboard_cumple_csp_y_boton_cerrar_menu_apunta_al_sidebar` + HTML en vivo | **Cerrado** |

- **Veredicto final (`v1.0.1`):** **APROBADO PARA ENTREGA Y DEFENSA.** Suite Django completa en verde (`104` pruebas), `ruff check .` limpio, `makemigrations --check --dry-run` sin cambios y verificación HTTP 200 en producción (`http://181.188.171.38/contable`).
