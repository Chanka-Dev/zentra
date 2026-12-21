# J-07 — Casos de prueba funcionales por módulo

- **Proyecto:** Zentra (sistema web Contable)
- **Versión:** 0.1
- **Fecha:** 14/12/2026
- **Responsable:** Jhoel Limber Apaza Astoraque
- **Colaborador de QA:** Cristian
- **Dependencia:** J-03 — Requerimientos funcionales
- **Estado:** Ejecución local parcial; 6/38 casos completados

## 1. Objetivo y alcance

Definir escenarios funcionales para guiar la revisión de los seis módulos contables. Cada caso incluye condiciones, pasos y resultado esperado. Este documento es un plan de pruebas: no representa resultados de ejecución ni certifica funciones que aún no estén implementadas.

## 2. Preparación y registro de resultados

- Ejecutar en un entorno de QA con una base de datos aislada; no usar información real ni de producción.
- Preparar usuarios de prueba con roles `admin`, `contador` y `consulta`.
- Crear cuentas de prueba activas e inactivas de distintos tipos, comprobantes de fechas diferentes y, cuando estén implementados, clientes, proveedores y obligaciones.
- Registrar para cada caso el resultado `Aprobado`, `Fallido`, `Bloqueado` o `Pendiente`, además de fecha, responsable y evidencia sin credenciales ni datos personales.
- Un caso solo se marca `Aprobado` después de ejecutar todos sus pasos y comprobar el resultado esperado.

## 3. Disponibilidad observada en `main` al 14/12/2026

| Módulo | Estado verificado | Implicación para QA |
|---|---|---|
| 1. Inicio y administración | Autenticación, dashboard y administración básica de usuarios están implementados. La información de empresa está en revisión en PR #27. | Ejecutar los casos disponibles; dejar información de empresa pendiente hasta integrar J-06. |
| 2. Plan de cuentas | API de consulta y mantenimiento implementada. La interfaz está en revisión en PR #23. | Probar la API disponible; la prueba por interfaz queda pendiente de integrar la UI. |
| 3. Comprobantes | API de consulta, creación, edición, confirmación y anulación implementada; existe una suite de pruebas automatizadas. El menú de la aplicación aún no habilita la interfaz del módulo. | Ejecutar los flujos por API en QA; dejar la validación de interfaz pendiente hasta que esté disponible. |
| 4. Libros contables | Vistas, modelos y rutas del módulo aún son marcadores vacíos. | Casos definidos, pero bloqueados hasta implementar el módulo. |
| 5. Cuentas por cobrar y pagar | Se verificaron en QA local flujos de ventas y compras a crédito, cuentas pendientes, cobros y pagos. | Ejecutar los casos restantes de cartera y registrar hallazgos de interfaz. |
| 6. Reportes | Vistas, modelos y rutas del módulo aún son marcadores vacíos. | Casos definidos, pero bloqueados hasta implementar el módulo. |

La disponibilidad debe volver a verificarse antes de ejecutar QA, porque puede cambiar al integrarse nuevos PR. La dependencia J-03 también debe revisarse contra su versión aprobada.

## 4. Módulo 1 — Inicio y administración

**Ejecución:** casos 01–07 disponibles en `main`; el caso 08 queda bloqueado hasta integrar J-06.

### J07-M1-01 — Inicio de sesión válido

- **Prioridad:** Alta.
- **Precondición:** disponer de una cuenta de prueba activa para cada rol.
- **Pasos:** abrir el sistema; ingresar credenciales válidas de `admin`, `contador` y `consulta` en ejecuciones separadas; iniciar sesión.
- **Resultado esperado:** cada usuario accede al dashboard y la interfaz muestra el nombre y rol de la sesión activa.

### J07-M1-02 — Credenciales incorrectas

- **Prioridad:** Alta.
- **Precondición:** estar en la pantalla de inicio de sesión.
- **Pasos:** ingresar un usuario inexistente o una contraseña incorrecta e intentar acceder.
- **Resultado esperado:** no se crea una sesión; aparece un mensaje de error y se mantiene disponible el formulario de acceso.

### J07-M1-03 — Cierre de sesión

- **Prioridad:** Alta.
- **Precondición:** haber iniciado sesión.
- **Pasos:** cerrar sesión; intentar volver al dashboard usando la URL anterior o el botón atrás del navegador.
- **Resultado esperado:** el usuario vuelve al inicio de sesión y no puede consultar páginas protegidas sin autenticarse de nuevo.

### J07-M1-04 — Dashboard con cuentas y sin cuentas activas

- **Prioridad:** Media.
- **Precondición:** preparar cuentas activas con y sin movimientos, una cuenta inactiva y una base de prueba sin cuentas activas para repetir el caso.
- **Pasos:** iniciar sesión y revisar los indicadores y el gráfico en cada conjunto de datos.
- **Resultado esperado:** los totales consideran el estado y la aceptación de movimientos correctamente; sin cuentas activas se presenta el estado vacío sin datos engañosos.

### J07-M1-05 — Acceso por rol

- **Prioridad:** Alta.
- **Precondición:** disponer de usuarios `admin`, `contador` y `consulta`.
- **Pasos:** revisar el menú de cada usuario; intentar abrir directamente la administración de usuarios con `contador` y `consulta`; repetir con `admin`.
- **Resultado esperado:** solo `admin` puede acceder a la gestión de usuarios; los demás reciben acceso denegado. El menú corresponde al rol autenticado.

### J07-M1-06 — Crear, editar y desactivar usuario

- **Prioridad:** Alta.
- **Precondición:** iniciar sesión como `admin`.
- **Pasos:** crear un usuario con datos válidos; intentar repetir el nombre de usuario y usar una contraseña débil; editar un usuario de prueba y desactivarlo.
- **Resultado esperado:** la creación válida se guarda; los datos duplicados o inválidos se rechazan con errores; la edición se conserva y el usuario desactivado no puede iniciar sesión.

### J07-M1-07 — Protección de la cuenta administradora propia

- **Prioridad:** Media.
- **Precondición:** iniciar sesión como `admin`.
- **Pasos:** intentar cambiar el propio rol para dejar de ser administrador y tratar de desactivar la propia cuenta.
- **Resultado esperado:** ambas operaciones se rechazan y la cuenta administradora conserva su rol y estado.

### J07-M1-08 — Información institucional

- **Prioridad:** Media.
- **Disponibilidad:** bloqueado hasta integrar J-06 (PR #27).
- **Precondición:** módulo de empresa disponible y usuario con permiso.
- **Pasos:** abrir información de empresa; guardar datos válidos; repetir con campos requeridos vacíos o formatos inválidos; volver a consultar el registro.
- **Resultado esperado:** los datos válidos persisten; los inválidos muestran mensajes claros y no alteran la información guardada.

## 5. Módulo 2 — Plan de cuentas

**Ejecución:** la API está disponible; los casos que requieren interfaz quedan pendientes hasta integrar la UI del módulo.

### J07-M2-01 — Consultar, buscar y filtrar cuentas

- **Prioridad:** Alta.
- **Precondición:** disponer de cuentas con distintos códigos, nombres, tipos y estados.
- **Pasos:** abrir el listado; buscar por código y por nombre; filtrar por tipo y estado; limpiar los filtros.
- **Resultado esperado:** se muestran solo las cuentas coincidentes, los filtros se combinan correctamente y al limpiar se recupera el listado.

### J07-M2-02 — Crear cuenta con jerarquía válida

- **Prioridad:** Alta.
- **Precondición:** contar con una cuenta padre activa que no acepte movimientos.
- **Pasos:** crear una cuenta hija con código, tipo, nivel, subtipo y naturaleza compatibles; guardar y volver a consultarla.
- **Resultado esperado:** la cuenta se guarda una sola vez, conserva el padre y aparece en el listado con su jerarquía.

### J07-M2-03 — Rechazar datos contables inconsistentes

- **Prioridad:** Alta.
- **Precondición:** iniciar sesión con permiso de escritura.
- **Pasos:** intentar crear cuentas con código duplicado, padre que no corresponde al código, padre inactivo, tipo distinto al padre, nivel incorrecto o cuenta agrupadora que acepte movimientos.
- **Resultado esperado:** cada intento inválido se rechaza con un error asociado al dato incorrecto; no se crea una cuenta parcial.

### J07-M2-04 — Editar una cuenta

- **Prioridad:** Media.
- **Precondición:** disponer de una cuenta de detalle editable.
- **Pasos:** cambiar el nombre de la cuenta; guardar y consultar de nuevo.
- **Resultado esperado:** los cambios válidos persisten y la jerarquía de la cuenta se mantiene.

### J07-M2-05 — Desactivar y reactivar sin borrar

- **Prioridad:** Alta.
- **Precondición:** disponer de una cuenta hija y una cuenta padre con subcuentas activas.
- **Pasos:** desactivar la hija; verificar que siga registrada; intentar desactivar el padre; reactivar la hija bajo un padre inactivo.
- **Resultado esperado:** la hija cambia de estado sin borrarse; se impide desactivar el padre con subcuentas activas y activar una hija cuyo padre está inactivo.

### J07-M2-06 — Permisos de solo consulta

- **Prioridad:** Alta.
- **Precondición:** iniciar sesión con el rol `consulta`.
- **Pasos:** consultar el plan de cuentas; intentar crear, editar o cambiar el estado de una cuenta.
- **Resultado esperado:** la consulta se permite y las operaciones de escritura se rechazan sin modificar datos.

## 6. Módulo 3 — Comprobantes contables

**Ejecución:** API disponible en `main`; registrar si el caso se ejecutó por interfaz o por API.

### J07-M3-01 — Consultar, buscar y filtrar comprobantes

- **Prioridad:** Alta.
- **Precondición:** contar con comprobantes de distintos tipos, fechas y estados.
- **Pasos:** buscar por número, concepto o referencia; filtrar por tipo, estado y rango de fechas; abrir el detalle de un resultado.
- **Resultado esperado:** el listado respeta los filtros y el detalle muestra cabecera y líneas del comprobante correcto.

### J07-M3-02 — Crear comprobante balanceado en borrador

- **Prioridad:** Alta.
- **Precondición:** iniciar sesión con rol `contador` o `admin`; usar cuentas de detalle activas.
- **Pasos:** crear un comprobante con dos o más líneas, débitos y créditos iguales, y solicitar guardarlo como borrador.
- **Resultado esperado:** se guarda como borrador con número correlativo, totales iguales y líneas asociadas.

### J07-M3-03 — Rechazar comprobante descuadrado

- **Prioridad:** Alta.
- **Precondición:** tener cuentas activas de detalle.
- **Pasos:** enviar un comprobante donde el total Debe difiera del total Haber e intentar confirmarlo.
- **Resultado esperado:** se rechaza con el error de cuadre y no queda un comprobante ni líneas parciales guardadas.

### J07-M3-04 — Validar líneas y cuentas

- **Prioridad:** Alta.
- **Precondición:** disponer de cuentas activas, inactivas y agrupadoras.
- **Pasos:** probar por separado una sola línea, importes negativos, más de dos decimales, ambos lados positivos en una línea, una línea en cero y el uso de una cuenta inactiva o agrupadora.
- **Resultado esperado:** cada entrada no válida se rechaza; ninguna cuenta no apta se acepta como línea contable.

### J07-M3-05 — Confirmar comprobante y proteger el estado

- **Prioridad:** Alta.
- **Precondición:** contar con un borrador balanceado.
- **Pasos:** confirmarlo; volver a consultar su estado; intentar editarlo y confirmarlo otra vez.
- **Resultado esperado:** queda confirmado con usuario y fecha de confirmación; no permite editarlo ni confirmarlo nuevamente.

### J07-M3-06 — Anulación con motivo

- **Prioridad:** Alta.
- **Precondición:** contar con un comprobante confirmado.
- **Pasos:** intentar anularlo sin motivo; repetir con un motivo; consultar el registro e intentar anularlo o editarlo otra vez.
- **Resultado esperado:** se rechaza el motivo vacío; con motivo queda anulado sin borrarse y no permite una segunda anulación ni edición.

### J07-M3-07 — Numeración por tipo y gestión

- **Prioridad:** Media.
- **Precondición:** base de QA limpia o correlativos conocidos.
- **Pasos:** crear varios comprobantes del mismo tipo y gestión; crear otro tipo y otra gestión; anular uno y crear otro del tipo inicial.
- **Resultado esperado:** cada secuencia es independiente por tipo y gestión y no reutiliza números anulados.

### J07-M3-08 — Permisos de lectura y escritura

- **Prioridad:** Alta.
- **Precondición:** probar sin sesión y con roles `consulta` y `contador`.
- **Pasos:** consultar listado, detalle y catálogo de cuentas; intentar crear, editar, confirmar y anular.
- **Resultado esperado:** sin sesión se exige autenticación; `consulta` puede leer pero no escribir; `contador` puede realizar operaciones permitidas.

## 7. Módulo 4 — Libros contables

**Referencia de requisitos:** J-03, RF-20 a RF-25.

**Disponibilidad:** APIs JSON del Libro diario y del Libro mayor disponibles; interfaz y exportación PDF pendientes.

### J07-M4-01 — Consultar libro diario por periodo

- **Prioridad:** Alta.
- **Precondición:** módulo implementado y comprobantes de varias fechas disponibles.
- **Pasos:** abrir el libro diario; consultar un periodo con movimientos y luego uno sin movimientos.
- **Resultado esperado:** se muestran los asientos del periodo solicitado de forma ordenada; el periodo vacío presenta un mensaje de estado vacío.

### J07-M4-02 — Generar mayor por cuenta y periodo

- **Prioridad:** Alta.
- **Precondición:** existir movimientos para más de una cuenta y en más de un periodo.
- **Pasos:** abrir el mayor; seleccionar una cuenta y un periodo; cambiar cada filtro por separado.
- **Resultado esperado:** el mayor contiene solo los movimientos de la cuenta y periodo seleccionados (RF-20, RF-21, RF-23).

### J07-M4-03 — Verificar débitos, créditos y saldo acumulado

- **Prioridad:** Alta.
- **Precondición:** preparar movimientos conocidos al Debe y al Haber para una cuenta.
- **Pasos:** consultar el mayor y recalcular manualmente el saldo con los movimientos mostrados.
- **Resultado esperado:** los débitos, créditos y saldo acumulado coinciden con los movimientos contabilizados (RF-22).

### J07-M4-04 — Verificar detalle de cada movimiento

- **Prioridad:** Media.
- **Precondición:** contar con comprobantes contabilizados con fecha, concepto y referencia.
- **Pasos:** consultar el mayor y revisar cada columna.
- **Resultado esperado:** cada fila presenta fecha, concepto, referencia del comprobante, débitos, créditos y saldo (RF-24).

### J07-M4-05 — Exportar libro mayor a PDF

- **Prioridad:** Media.
- **Precondición:** tener un mayor con resultados.
- **Pasos:** exportar a PDF; abrir el archivo y compararlo con la cuenta y periodo consultados.
- **Resultado esperado:** el PDF se genera y conserva los filtros, movimientos, importes y saldos mostrados (RF-25).

## 8. Módulo 5 — Cuentas por cobrar y pagar

**Referencia de requisitos:** J-03, RF-26 a RF-34.

**Disponibilidad:** módulo disponible en el entorno QA local; se puede registrar ventas y compras a crédito y consultar la cartera.

### J07-M5-01 — Registrar venta a crédito

- **Prioridad:** Alta.
- **Precondición:** módulo implementado y cliente de prueba disponible.
- **Pasos:** registrar una venta a crédito asociada al cliente; guardar y consultar su cuenta pendiente.
- **Resultado esperado:** se registra la obligación a cobrar vinculada al cliente correcto (RF-26).

### J07-M5-02 — Registrar compra a crédito

- **Prioridad:** Alta.
- **Precondición:** módulo implementado y proveedor de prueba disponible.
- **Pasos:** registrar una compra a crédito asociada al proveedor; guardar y consultar la obligación.
- **Resultado esperado:** se registra la obligación a pagar vinculada al proveedor correcto (RF-27).

### J07-M5-03 — Consultar saldos por cobrar y por pagar

- **Prioridad:** Alta.
- **Precondición:** contar con obligaciones pendientes de varios clientes y proveedores.
- **Pasos:** consultar el total pendiente de un cliente y luego el de un proveedor.
- **Resultado esperado:** los saldos se muestran asociados a la persona correcta y no se mezclan las cuentas por cobrar con las cuentas por pagar (RF-28, RF-29, RF-34).

### J07-M5-04 — Registrar cobro o pago

- **Prioridad:** Alta.
- **Precondición:** disponer de una obligación pendiente.
- **Pasos:** registrar un cobro de cliente; verificar el saldo; registrar un pago a proveedor y volver a consultar.
- **Resultado esperado:** cada operación actualiza el saldo pendiente correspondiente y queda asociada a la obligación (RF-30).

### J07-M5-05 — Vencimientos y alertas

- **Prioridad:** Alta.
- **Precondición:** preparar obligaciones con vencimiento futuro, próximo y vencido.
- **Pasos:** consultar las cuentas por cobrar y pagar antes y después de sus fechas de vencimiento.
- **Resultado esperado:** se muestran las fechas establecidas y se distinguen obligaciones próximas a vencer de las vencidas (RF-31, RF-32).

### J07-M5-06 — Historial de cobros y pagos

- **Prioridad:** Media.
- **Precondición:** tener una obligación con al menos un cobro o pago registrado.
- **Pasos:** abrir el historial del cliente y del proveedor; revisar fecha, importe y saldo relacionado.
- **Resultado esperado:** se consulta el historial correcto sin mezclar cobros con pagos (RF-33, RF-34).

## 9. Módulo 6 — Estados financieros y reportes

**Referencia de requisitos:** J-03, RF-35 a RF-41.

**Disponibilidad:** bloqueado en `main`; las rutas del módulo están vacías.

### J07-M6-01 — Generar reportes con datos contables

- **Prioridad:** Alta.
- **Precondición:** módulo implementado y registros contables confirmados en el periodo de prueba.
- **Pasos:** generar los reportes con el mismo periodo y comparar sus cifras con los comprobantes y libros.
- **Resultado esperado:** los reportes reúnen los datos registrados en los módulos contables y no duplican operaciones (RF-35, RF-40).

### J07-M6-02 — Balance general

- **Prioridad:** Alta.
- **Precondición:** tener saldos de activos, pasivos y patrimonio conocidos.
- **Pasos:** generar el balance general para el periodo; revisar las cuentas y totales de cada grupo.
- **Resultado esperado:** presenta activos, pasivos y patrimonio con importes derivados de los saldos contables (RF-36).

### J07-M6-03 — Estado de resultados

- **Prioridad:** Alta.
- **Precondición:** tener ingresos, costos y gastos conocidos en el periodo.
- **Pasos:** generar el estado de resultados; comparar cada grupo y el resultado final con los movimientos del periodo.
- **Resultado esperado:** ingresos, costos y gastos corresponden al periodo seleccionado y sus importes concuerdan con los registros (RF-37).

### J07-M6-04 — Consultar un periodo determinado

- **Prioridad:** Alta.
- **Precondición:** disponer de operaciones en más de un periodo.
- **Pasos:** generar cada reporte para un rango de fechas; cambiar el rango y consultar nuevamente.
- **Resultado esperado:** cada reporte refleja solamente la información financiera del periodo elegido (RF-38).

### J07-M6-05 — Exportar y revisar presentación

- **Prioridad:** Media.
- **Precondición:** tener un reporte generado con resultados.
- **Pasos:** exportar el reporte a PDF; abrirlo y revisar títulos, periodo, cuentas, importes y orden de la información.
- **Resultado esperado:** el PDF se genera correctamente y presenta la información contable clara y ordenadamente (RF-39, RF-41).

## 10. Registro de ejecución para Cristian

### 10.1 Ejecución exploratoria en entorno local

Esta ejecución es una revisión preliminar y no equivale a completar ni aprobar individualmente los casos J07.

- **Fecha:** 20/12/2026.
- **Entorno:** aplicación local en `http://127.0.0.1:8000/`; PostgreSQL 18 en Docker, puerto local `5434`.
- **Datos:** base preparada con el caso contable J-05. No se registraron credenciales en este documento.
- **Pruebas automatizadas:** PowerShell: `$env:DB_PORT='5434'; .\.venv\Scripts\python.exe manage.py test --verbosity 1` — 102 pruebas aprobadas (`OK`) en 778.539 segundos; comprobación del sistema Django sin problemas. La suite utilizó una base de pruebas temporal.
- **Recorrido de interfaz:** dashboard, empresa, usuarios, plan de cuentas, comprobantes, libros diario y mayor, cartera y reportes respondieron HTTP 200 con sesión iniciada.
- **Comprobación de datos:** el libro diario mostró 25 comprobantes y los libros/reportes mostraron totales Debe y Haber de Bs 287.520,00.
- **Alcance pendiente:** la exploración no cubrió todos los pasos de los casos, incluidos roles, entradas inválidas, creación/edición/anulación, datos vacíos y exportación PDF. Los casos aprobados se registran por separado en la sección 10.3.

### 10.2 Incidencia observada

| Referencia | Resultado | Fecha | Evidencia o incidencia |
|---|---|---|---|
| Hallazgo exploratorio del dashboard (relacionado con J07-M1-04) | Fallido | 20/12/2026 | La plantilla `templates/core/dashboard.html` establece el contenedor del gráfico con estilo en línea de 300 px. La política CSP `style-src 'self'` de `core/middleware.py` bloquea ese estilo: el navegador registra un error y el contenedor queda en 150 px. Reproducir iniciando sesión y abriendo `/`. Corregir moviendo las reglas a una hoja CSS externa y repetir la comprobación. No se creó un issue en GitHub durante esta ejecución local. |
| K11-02 — prefijo de moneda duplicado en Compras y POS (relacionado con J07-M5-01 y J07-M5-02) | Fallido | 20/12/2026 | En Compras y POS los importes se muestran como `Bs Bs 36,00` y `Bs Bs 58,00`. En `static/js/modulos/compras.js` y `static/js/modulos/pos.js` se antepone `Bs ` al resultado de `Contable.moneda`, que ya incluye el símbolo por defecto. El defecto es de presentación; los importes registrados en cartera se muestran correctamente. Issue remoto no creado. |

### 10.3 Registro formal por caso

Ejecución manual en la base aislada `contable_qa_k11`, aplicación local `http://127.0.0.1:8001/`, con el usuario de prueba de rol contador. Fecha: 20/12/2026. Los resultados aprobados corresponden a la ejecución de todos los pasos descritos para cada caso.

| Caso | Resultado (Aprobado/Fallido/Bloqueado/Pendiente) | Fecha | Evidencia o incidencia |
|---|---|---|---|
| J07-M1-01 | Pendiente | | |
| J07-M1-02 | Pendiente | | |
| J07-M1-03 | Pendiente | | |
| J07-M1-04 | Pendiente | | |
| J07-M1-05 | Pendiente | | |
| J07-M1-06 | Pendiente | | |
| J07-M1-07 | Pendiente | | |
| J07-M1-08 | Pendiente | | |
| J07-M2-01 | Pendiente | | |
| J07-M2-02 | Pendiente | | |
| J07-M2-03 | Pendiente | | |
| J07-M2-04 | Pendiente | | |
| J07-M2-05 | Pendiente | | |
| J07-M2-06 | Pendiente | | |
| J07-M3-01 | Pendiente | | |
| J07-M3-02 | Pendiente | | |
| J07-M3-03 | Pendiente | | |
| J07-M3-04 | Pendiente | | |
| J07-M3-05 | Pendiente | | |
| J07-M3-06 | Pendiente | | |
| J07-M3-07 | Pendiente | | |
| J07-M3-08 | Pendiente | | |
| J07-M4-01 | Pendiente | | |
| J07-M4-02 | Pendiente | | |
| J07-M4-03 | Pendiente | | |
| J07-M4-04 | Pendiente | | |
| J07-M4-05 | Pendiente | | |
| J07-M5-01 | Aprobado | 20/12/2026 | POS: venta a crédito de Bs 58,00 a Cliente ficticio J-05. Se generó `CXC-VTA-2026-00003`, con saldo Bs 58,00 y vencimiento 19/01/2027. |
| J07-M5-02 | Aprobado | 20/12/2026 | Compras: `COMP-2026-00003`, recibida y contabilizada por Bs 36,00. Se generó `CXP-COMP-2026-00003` para Alimentos Andinos S.A., saldo Bs 36,00 y vencimiento 19/01/2027. |
| J07-M5-03 | Aprobado | 20/12/2026 | En Cartera se filtraron las obligaciones por Cliente ficticio J-05 y Alimentos Andinos S.A. Los saldos pendientes asociados suman Bs 3.672,00 para el cliente y Bs 4.488,00 para el proveedor; el saldo de proveedor coincide con el resumen de CxP. |
| J07-M5-04 | Aprobado | 20/12/2026 | Cartera: se registraron cobros parciales y finales de una CxC (Bs 400,00 y Bs 600,00) y pagos parciales y finales de una CxP (Bs 2.500,00 y Bs 5.500,00); se verificó la actualización de saldos y estados. |
| J07-M5-05 | Aprobado | 20/12/2026 | Se revisaron obligaciones con vencimiento futuro y vencido: la CxC de Distribuidora Illimani con vencimiento 22/12/2026 aparece Parcial; la de 10/12/2026 aparece Vencida. El filtro y el KPI de vencidas identificaron una cuenta. |
| J07-M5-06 | Aprobado | 20/12/2026 | Se consultaron los historiales de cobros y pagos de las obligaciones probadas en J07-M5-04; los movimientos aparecen en el historial correspondiente a cada tipo. |
| J07-M6-01 | Pendiente | | |
| J07-M6-02 | Pendiente | | |
| J07-M6-03 | Pendiente | | |
| J07-M6-04 | Pendiente | | |
| J07-M6-05 | Pendiente | | |

Asignar `Aprobado` solo después de ejecutar todos los pasos y verificar el resultado esperado. Determinar `Bloqueado` según la disponibilidad actual de la funcionalidad.

### 10.4 Revalidación y cierre técnico por el líder (`v1.0.1`, 20/12/2026)

- **`K11-01` (Dashboard / `J07-M1-04`):** **Resuelto y revalidado.** Se eliminó el estilo en línea de `templates/core/dashboard.html` moviéndolo a `.dashboard-chart-wrap` en `static/css/contable.css`. Test de regresión añadido en `core/tests.py` (`test_dashboard_cumple_csp_y_boton_cerrar_menu_apunta_al_sidebar`).
- **`K11-02` (Operaciones / `J07-M5-01`, `J07-M5-02`):** **Resuelto y revalidado.** Se corrigió el prefijo `Bs` duplicado en `static/js/modulos/compras.js`, `static/js/modulos/pos.js` y adicionalmente en `static/js/modulos/inventario.js`. Test de regresión añadido en `operaciones/tests.py` (`test_js_operaciones_no_duplica_prefijo_moneda`).
- **`AV-01` (Navegación móvil/tablet):** **Resuelto y revalidado.** Se agregó `data-bs-target="#contableSidebar"` al botón de cierre en `templates/base.html`.
- **Nota de alcance sobre exportación PDF (`M4`/`M6`):** la exportación se realiza mediante **vista de impresión CSS** (`static/css/reportes.css`, `Ctrl+P` → Guardar como PDF); no existe generador PDF server-side en esta versión `v1.0.1`. Los módulos `M1`–`M6` y `Operaciones` quedaron cubiertos por la suite automatizada completa de Django (`104/104` tests OK) y verificación HTTP en producción.
