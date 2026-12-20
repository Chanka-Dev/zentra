# K-12 / A-09 — Revisión responsive en móvil y tablet

- **Proyecto:** Zentra / Contable — Sistema Web de Gestión Contable (Diseño Web II, UPDS)
- **Tarea:** `K-12` (QA responsive) en conjunto con `A-09` (revisión responsive de frontend)
- **Responsables de la sesión:** Cristian (QA) y Andy (frontend)
- **Fecha de la sesión:** 20/12/2026 (revisión inicial)
- **Referencias:** `docs/manual/J-09-manual-usuario.md`, `docs/qa/J-07-casos-prueba-funcionales.md`, `docs/defensa/P-20-guia-defensa-pedro-y-ensayo.md`
- **Estado:** Revisión local inicial documentada; 2 ajustes visuales abiertos; revisión de Andy y cierre pendientes

> Este documento registra resultados preliminares de Cristian con capturas reales. La validación conjunta con Andy sigue pendiente; no se considera cerrada ninguna vista sin esa revisión.

## 1. Objetivo

Probar todas las vistas del sistema en resoluciones de móvil y tablet, registrar los hallazgos en la **lista de ajustes visuales** y cerrarla cuando cada ajuste esté corregido y verificado por QA y frontend.

## 2. Alcance y dispositivos

### 2.1 Resoluciones de prueba

| Dispositivo | Ancho × alto (px) | Franja de breakpoint | Uso |
|---|---|---|---|
| Móvil pequeño | 360 × 800 | `<= 575.98px` (`max-width: 575px`) | Navegación con menú lateral colapsado, tablas y modales |
| Móvil moderno | 390 × 844 | `<= 575.98px` | Vista principal de móvil |
| Tablet | 768 × 1024 | `<= 767.98px` (`max-width: 767.98px`) | Menú lateral y tablas en ancho intermedio |
| Tablet horizontal (verificación rápida) | 1024 × 768 | `>= 992px` (sidebar fijo) | Confirmar que el layout de escritorio no rompe en tablet |

- Navegador: Chrome o Edge actualizado, usando el modo dispositivo de DevTools o ventana redimensionada.
- Probar también con el menú lateral abierto y cerrado, y con al menos una vista con datos y una sin datos.

### 2.2 Criterios visuales de aceptación

1. Sin desplazamiento horizontal de la página (`scrollWidth <= ancho del viewport`).
2. Menú lateral y barra superior usables, sin solapamiento con el contenido.
3. Botones, filtros, campos y enlaces legibles y accionables (área táctil suficiente).
4. Tablas contenidas en su contenedor con scroll horizontal interno, sin romper la página.
5. Modales y formularios dentro del viewport, con scroll interno y botón de cierre accesible.
6. Gráficos Chart.js y leyendas se redimensionan sin desbordar ni recortarse.
7. Textos, importes, fechas y mensajes (éxito/error/vacío) sin cortes ni solapamientos.
8. Sin errores de JavaScript en la consola del navegador durante la interacción revisada.

## 3. Inventario de vistas y registro de ejecución

Marcar cada celda como `Aprobado`, `Fallido`, `Bloqueado` o `Pendiente`; si hay fallo, referenciar el ID del ajuste en la lista de la sección 4.

| # | Vista | Ruta | Plantilla | Móvil 360/390 | Tablet 768 | Evidencia | Observador |
|---|---|---|---|---|---|---|---|
| 1 | Inicio de sesión | `/login/` | `core/login.html` | Pendiente | Pendiente | [360](./capturas/K-12/login-360.png) · [390](./capturas/K-12/login-390.png) · [768](./capturas/K-12/login-768.png) · [1024](./capturas/K-12/login-1024.png) | Cristian (preliminar) |
| 2 | Dashboard | `/` | `core/dashboard.html` | Fallido (AV-01, AV-02) | Fallido (AV-01) | [360](./capturas/K-12/dashboard-360.png) · [menú](./capturas/K-12/dashboard-360-menu-abierto.png) · [390](./capturas/K-12/dashboard-390.png) · [768](./capturas/K-12/dashboard-768.png) | Cristian (preliminar) |
| 3 | Información de la empresa | `/empresa/` | `core/empresa.html` | Pendiente | Pendiente | [360](./capturas/K-12/empresa-360.png) · [390](./capturas/K-12/empresa-390.png) · [768](./capturas/K-12/empresa-768.png) | Cristian (preliminar) |
| 4 | Usuarios y permisos | `/usuarios/` | `core/usuarios.html` | Pendiente | Pendiente | [360](./capturas/K-12/usuarios-360.png) · [390](./capturas/K-12/usuarios-390.png) · [768](./capturas/K-12/usuarios-768.png) | Cristian (preliminar) |
| 5 | Plan de cuentas | `/cuentas/plan-cuentas/` | `cuentas/plan_cuentas.html` | Pendiente | Pendiente | [360](./capturas/K-12/plan-cuentas-360.png) · [390](./capturas/K-12/plan-cuentas-390.png) · [768](./capturas/K-12/plan-cuentas-768.png) | Cristian (preliminar) |
| 6 | Comprobantes contables | `/comprobantes/` | `comprobantes/lista.html` | Pendiente | Pendiente | [360](./capturas/K-12/comprobantes-360.png) · [390](./capturas/K-12/comprobantes-390.png) · [768](./capturas/K-12/comprobantes-768.png) | Cristian (preliminar) |
| 7 | Libro diario | `/libros/diario/` | `libros/diario.html` | Pendiente | Pendiente | [360](./capturas/K-12/libro-diario-360.png) · [390](./capturas/K-12/libro-diario-390.png) · [768](./capturas/K-12/libro-diario-768.png) | Cristian (preliminar) |
| 8 | Libro mayor | `/libros/mayor/` | `libros/mayor.html` | Pendiente | Pendiente | [360](./capturas/K-12/libro-mayor-360.png) · [390](./capturas/K-12/libro-mayor-390.png) · [768](./capturas/K-12/libro-mayor-768.png) | Cristian (preliminar) |
| 9 | Clientes y proveedores (Terceros) | `/cartera/terceros/` | `cartera/terceros.html` | Pendiente | Pendiente | [360](./capturas/K-12/terceros-360.png) · [390](./capturas/K-12/terceros-390.png) · [768](./capturas/K-12/terceros-768.png) | Cristian (preliminar) |
| 10 | Cuentas por cobrar y pagar | `/cartera/cuentas/` | `cartera/cuentas.html` | Pendiente | Pendiente | [360](./capturas/K-12/cartera-360.png) · [390](./capturas/K-12/cartera-390.png) · [768](./capturas/K-12/cartera-768.png) | Cristian (preliminar) |
| 11 | Inventario y Kardex | `/operaciones/inventario/` | `operaciones/inventario.html` | Pendiente | Pendiente | [360](./capturas/K-12/inventario-360.png) · [390](./capturas/K-12/inventario-390.png) · [768](./capturas/K-12/inventario-768.png) · [modal](./capturas/K-12/inventario-modal-360-footer-visible.png) | Cristian (preliminar) |
| 12 | Compras | `/operaciones/compras/` | `operaciones/compras.html` | Pendiente | Pendiente | [360](./capturas/K-12/compras-360.png) · [390](./capturas/K-12/compras-390.png) · [768](./capturas/K-12/compras-768.png) | Cristian (preliminar) |
| 13 | Punto de venta (POS) | `/operaciones/pos/` | `operaciones/pos.html` | Pendiente | Pendiente | [360](./capturas/K-12/pos-360.png) · [390](./capturas/K-12/pos-390.png) · [768](./capturas/K-12/pos-768.png) | Cristian (preliminar) |
| 14 | Reporte: Balance general | `/reportes/balance-general/` | `reportes/balance_general.html` | Pendiente | Pendiente | [360](./capturas/K-12/balance-general-360.png) · [390](./capturas/K-12/balance-general-390.png) · [768](./capturas/K-12/balance-general-768.png) | Cristian (preliminar) |
| 15 | Reporte: Estado de resultados | `/reportes/estado-resultados/` | `reportes/estado_resultados.html` | Pendiente | Pendiente | [360](./capturas/K-12/estado-resultados-360.png) · [390](./capturas/K-12/estado-resultados-390.png) · [768](./capturas/K-12/estado-resultados-768.png) | Cristian (preliminar) |
| 16 | Reporte: Comprobantes | `/reportes/comprobantes/` | `reportes/comprobantes.html` | Pendiente | Pendiente | [360](./capturas/K-12/reporte-comprobantes-360.png) · [390](./capturas/K-12/reporte-comprobantes-390.png) · [768](./capturas/K-12/reporte-comprobantes-768.png) | Cristian (preliminar) |
| 17 | Reporte: Movimientos por cuenta | `/reportes/movimientos-cuenta/` | `reportes/movimientos_cuenta.html` | Pendiente | Pendiente | [360](./capturas/K-12/movimientos-cuenta-360.png) · [390](./capturas/K-12/movimientos-cuenta-390.png) · [768](./capturas/K-12/movimientos-cuenta-768.png) | Cristian (preliminar) |
| 18 | Reporte: Resumen de ingresos y gastos | `/reportes/resumen-ingresos-gastos/` | `reportes/resumen_ingresos_gastos.html` | Pendiente | Pendiente | [360](./capturas/K-12/resumen-ingresos-gastos-360.png) · [390](./capturas/K-12/resumen-ingresos-gastos-390.png) · [768](./capturas/K-12/resumen-ingresos-gastos-768.png) | Cristian (preliminar) |
| 19 | Página 404 | Ruta inexistente | `404.html` | Pendiente | Pendiente | [360](./capturas/K-12/pagina-404-360.png) · [390](./capturas/K-12/pagina-404-390.png) · [768](./capturas/K-12/pagina-404-768.png) | Cristian (preliminar) |
| 20 | Página 500 | `DEBUG=False` (provocar error controlado en entorno local) | `500.html` | Bloqueado | Bloqueado | No se provocó un error 500 ni se cambió la configuración del servidor. | Cristian |

### 3.1 Resultado preliminar de la revisión

- Se capturaron las 19 vistas accesibles (login, 17 vistas autenticadas y 404) a 360 × 800, 390 × 844 y 768 × 1024; login también a 1024 × 768. La revisión rápida de 1024 × 768 incluyó las 17 vistas autenticadas y la 404.
- Todas las rutas autenticadas revisadas respondieron HTTP 200; la ruta inexistente respondió HTTP 404, como se esperaba. No se detectó desbordamiento horizontal del documento en las medidas realizadas. Las tablas anchas revisadas usan contenedores con scroll interno; se requiere completar la comprobación de cada interacción y del contenido visible con Andy.
- Al abrir el menú móvil y pulsar «Cerrar menú», el menú permaneció abierto y el navegador registró un `TypeError` de Bootstrap relacionado con `backdrop` (AV-01).
- El modal «Nuevo producto» en 360 × 800 permitió desplazarse hasta el botón «Guardar producto»; no se guardó ningún dato. Captura: [inventario-modal-360-footer-visible.png](./capturas/K-12/inventario-modal-360-footer-visible.png).
- No se registraron excepciones JavaScript durante la navegación estática de las 17 vistas autenticadas en 1024 × 768. El dashboard sí conserva una advertencia CSP del gráfico, documentada previamente como K11-01.
- La vista 500 queda bloqueada: probarla requiere configurar `DEBUG=False` y provocar un error controlado en un servidor de pruebas. No se modificó esa configuración.

Esta ejecución es una revisión inicial de Cristian, no una sesión conjunta ni una validación de Andy. Las celdas que siguen pendientes requieren completar la revisión visual/interactiva y obtener la conformidad de frontend.

### 3.2 Elementos interactivos a revisar por vista

- Menú lateral desplegado/colapsado y barra superior.
- Filtros, buscador, botones de acción y paginación de DataTables.
- Modales de crear/editar/detalle y confirmaciones (anular, desactivar, etc.).
- Mensajes de éxito, error y estados vacíos.
- Gráficos Chart.js (reportes y dashboard) y tablas con scroll.

### 3.3 Condiciones de la sesión

- Usar la base local de demostración con datos ficticios; no registrar credenciales ni datos personales en capturas ni en este documento.
- Probar con un usuario con permisos de escritura para alcanzar modales y acciones, y con rol `consulta` si se desea verificar la vista restringida.
- Registrar fecha, participantes reales y evidencia verificable; no completar por inferencia.

## 4. Lista de ajustes visuales

Cada hallazgo debe tener un ID secuencial (`AV-01`, `AV-02`, …), una captura y una severidad. La lista se considera **cerrada** solo cuando todos los ajustes están en estado `Resuelto` y `Verificado` (ver sección 5).

**Severidad:** `Bloqueante` (impide operar en el dispositivo) · `Alta` (deteriora gravemente la usabilidad) · `Media` (problema visible con solución sencilla) · `Baja` (detalle estético).

| ID | Vista / ruta | Dispositivo | Hallazgo | Severidad | Ajuste propuesto | Responsable | Estado | Evidencia |
|---|---|---|---|---|---|---|---|---|
| AV-01 | Navegación del layout autenticado (reproducido en `/`) | Móvil 360/390 y tablet 768 | El botón «Cerrar menú» no cierra el menú lateral; permanece la clase `show` y se registra `TypeError: Cannot read properties of undefined (reading 'backdrop')`. Reproducido en los tres anchos. | Media | Revisar el cierre del offcanvas y verificar botón, backdrop y estado del menú. | Andy | Abierto | [menú abierto en 360](./capturas/K-12/dashboard-360-menu-abierto.png) |
| AV-02 | Dashboard (`/`) — relacionado con K11-01 | Móvil 360 | El gráfico se presenta en un canvas de 279 × 150 px aunque la plantilla espera 300 px de alto; además, la CSP bloquea el estilo en línea. Es el mismo hallazgo visual ya registrado en K11-01, no un issue nuevo. | Media | Corregir y revalidar junto con K11-01; mover el estilo a CSS permitido por la CSP y comprobar el tamaño en móvil/tablet. | Andy | Abierto | [Dashboard 360](./capturas/K-12/dashboard-360.png) · [K-11](./K-11-ejecutar-pruebas-funcionales-por-modulo.md) |

Estados posibles: `Abierto`, `En corrección`, `Resuelto`, `Verificado`.

## 5. Cierre de la lista de ajustes visuales

Para marcar la tarea `K-12`/`A-09` como cerrada se requiere:

1. Las 20 vistas de la sección 3 revisadas en móvil y tablet (ninguna en `Pendiente`; las bloqueadas justificadas).
2. Todos los ajustes `AV-xx` corregidos, re-capturados y verificados por QA y frontend.
3. Sin hallazgos `Bloqueante` ni `Alta` abiertos.
4. Capturas de evidencia guardadas y enlazadas en la tabla (sin credenciales ni datos personales).
5. Registro de la sesión y de los acuerdos en el acta de Sprint 3 (`docs/actas/acta-sprint-3-borrador.md` → documento final) y en las tarjetas `K-12`/`A-09` de Paddock.

### 5.1 Evidencia sugerida

- Ruta propuesta para capturas: `docs/qa/capturas/K-12/` con nombres `vista-dispositivo.png` (por ejemplo, `pos-movil-390.png`, `balance-general-tablet-768.png`).
- Anotar en la tabla de ejecución el nombre de archivo o enlace, el responsable y la fecha.

### 5.2 Validación final

| Rol | Nombre | Estado | Fecha |
|---|---|---|---|
| QA responsive (`K-12`) | Cristian | Revisión preliminar; cierre pendiente | 20/12/2026 |
| Revisión responsive frontend (`A-09`) | Andy | Pendiente de revisión y validación | |

## 6. Referencias

- `docs/defensa/P-20-guia-defensa-pedro-y-ensayo.md` — tareas pendientes de cierre (`K-12`, `A-09`).
- `docs/qa/J-07-casos-prueba-funcionales.md` — formato de registro de resultados QA.
- `static/css/contable.css`, `static/css/reportes.css`, `static/css/zentra-theme.css`, `static/css/zentra-pages.css` — estilos y breakpoints del sistema.
- `docs/manual/J-09-manual-usuario.md` — recorrido funcional de las vistas.
