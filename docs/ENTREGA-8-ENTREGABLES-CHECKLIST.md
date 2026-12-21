# Checklist y paquete de los 8 entregables (`J-12`)

- **Proyecto:** Zentra / Contable — Sistema Web de Gestión Contable (Diseño Web II, UPDS)
- **Versión de entrega:** `v1.0.1` (20 de diciembre de 2026)
- **Defensa:** lunes 21 de diciembre de 2026
- **Entorno en vivo:** `http://181.188.171.38/contable`
- **Repositorio:** `https://github.com/Chanka-Dev/zentra`
- **Nota de autoría:** consolidado por Pedro (rescate `J-12`) para el cierre previo a la defensa.

---

| # | Entregable oficial | Ubicación / Evidencia en repositorio | Estado | Observaciones |
|---|---|---|---|---|
| 1 | Documento de requerimientos funcionales | [`docs/requerimientos/J-03-requerimientos-funcionales.pdf`](requerimientos/J-03-requerimientos-funcionales.pdf) | **Listo** | Aprobado en Sprint 1 (`J-03`, `P-09`). |
| 2 | Prototipo de interfaces (navegable) | Rama `mockups-cris`, [`docs/[C-03] Revisión de consistencia visual mockups módulos 1 y 2.pdf.pdf`](%5BC-03%5D%20Revisi%C3%B3n%20de%20consistencia%20visual%20mockups%20m%C3%B3dulos%201%20y%202.pdf.pdf) y capturas en [`docs/qa/capturas/K-12/`](qa/capturas/K-12/) | **Listo** | Recordar abrir el enlace real del archivo Figma compartido durante la exposición. |
| 3 | Diagrama de base de datos | [`docs/diagramas/DiagramaClases.png`](diagramas/DiagramaClases.png) | **Listo** | Complementado con las migraciones Django de las 7 apps (`core`, `cuentas`, `comprobantes`, `libros`, `cartera`, `reportes`, `operaciones`). |
| 4 | Código fuente | `https://github.com/Chanka-Dev/zentra` (tag **`v1.0.1`**) | **Listo** | CI en verde, `ruff` limpio, suite de pruebas `104/104 OK`. |
| 5 | Sistema web funcional | `http://181.188.171.38/contable` | **Listo** | Módulos M1–M6 + Inventario PEPS/Kardex, Compras y POS en vivo; defectos QA `K11-01`, `K11-02` y `AV-01` corregidos. |
| 6 | Base de datos con datos de prueba | [`docs/dump_contable_v1.0.sql`](dump_contable_v1.0.sql) + comandos semilla | **Listo** | Incluye `cargar_datos_contables_prueba`, `cargar_datos_cartera_prueba` y `cargar_datos_operaciones_prueba`. |
| 7 | Manual básico de usuario | [`docs/manual/J-09-manual-usuario.md`](manual/J-09-manual-usuario.md) + 16 capturas en [`docs/manual/capturas/`](manual/capturas/) | **Listo** | Sección 11 (**Reportes**) actualizada y 5 capturas `J-09-12..16` agregadas en `v1.0.1`. |
| 8 | Presentación y demostración | Plantilla en `docs/` (`C-07`), guía de defensa de Pedro [`docs/defensa/P-20-guia-defensa-pedro-y-ensayo.md`](defensa/P-20-guia-defensa-pedro-y-ensayo.md) y de Cristian [`docs/defensa/K-14-defensa-individual-cristian.md`](defensa/K-14-defensa-individual-cristian.md) | **Parcial** | Faltan las diapositivas finales externas (`J-10`) y guion grupal (`J-11`) a cargo de Jhoel. |

---

## Evidencia complementaria de calidad y gestión
- **Casos de prueba y QA:** [`docs/qa/J-07-casos-prueba-funcionales.md`](qa/J-07-casos-prueba-funcionales.md), [`docs/qa/K-11-ejecutar-pruebas-funcionales-por-modulo.md`](qa/K-11-ejecutar-pruebas-funcionales-por-modulo.md), [`docs/qa/K-12-revision-responsive-movil-tablet.md`](qa/K-12-revision-responsive-movil-tablet.md), [`docs/qa/K-13-regresion-final-antes-entrega.md`](qa/K-13-regresion-final-antes-entrega.md).
- **Actas de sprint:** [`docs/actas/`](actas/) (`acta-sprint-1-final.md`, `acta-sprint-2-final.md`, `acta-sprint-3-borrador.md`).
- **Caso contable base:** [`docs/qa/J-05-caso-contable-prueba.xlsx`](qa/J-05-caso-contable-prueba.xlsx).
- **Instalación y operación:** [`README.md`](../README.md).
