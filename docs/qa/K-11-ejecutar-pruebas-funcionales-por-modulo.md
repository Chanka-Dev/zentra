# [K-11] Ejecutar pruebas funcionales por módulo y reportar issues

- **Proyecto:** Zentra / Contable — Sistema Web de Gestión Contable
- **Tipo:** Tarea local de QA
- **Responsable:** Cristian
- **Fecha de registro:** 20/12/2026
- **Referencia principal:** [J-07 — Casos de prueba funcionales](J-07-casos-prueba-funcionales.md)
- **Estado:** Avance formal 6/38 casos; ejecución local parcial; casos restantes, gestión de issues, correcciones y revalidación pendientes

## 1. Objetivo

Ejecutar los casos funcionales de J-07 contra el sistema cargado con los datos de prueba J-05, registrar evidencia por módulo y dar seguimiento a los defectos encontrados.

## 2. Alcance

La ejecución formal cubre los seis módulos de J-07:

1. Inicio y administración.
2. Plan de cuentas.
3. Comprobantes contables.
4. Libros contables.
5. Cuentas por cobrar y pagar.
6. Estados financieros y reportes.

Una navegación exitosa a una pantalla o una prueba automatizada no se considera aprobación de un caso J-07. Cada caso se aprueba únicamente después de ejecutar todos sus pasos y verificar el resultado esperado.

## 3. Entorno y datos

- **Aplicación QA local:** `http://127.0.0.1:8001/`.
- **Base de datos:** PostgreSQL 18 en Docker, expuesto localmente en el puerto `5434`.
- **Datos funcionales:** base aislada `contable_qa_k11`, preparada con el caso contable J-05 y registros QA.
- **Seguridad de la evidencia:** no incluir credenciales ni datos personales.
- **GitHub:** este documento es local. No se crearon ni actualizaron issues remotos durante esta ejecución.

## 4. Resultados de la ejecución preliminar

### 4.1 Pruebas automatizadas

Comando ejecutado en PowerShell:

```powershell
$env:DB_PORT='5434'
.\.venv\Scripts\python.exe manage.py test --verbosity 1
```

**Resultado:** 102 pruebas aprobadas (`OK`) en 778.539 segundos. La comprobación del sistema Django no reportó problemas. La suite utilizó una base de pruebas temporal.

### 4.2 Recorrido exploratorio de interfaz

Con sesión iniciada, estas 13 rutas respondieron HTTP 200:

`/`, `/empresa/`, `/usuarios/`, `/cuentas/plan-cuentas/`, `/comprobantes/`, `/libros/diario/`, `/libros/mayor/`, `/cartera/terceros/`, `/cartera/cuentas/`, `/reportes/balance-general/`, `/reportes/estado-resultados/`, `/reportes/comprobantes/` y `/reportes/movimientos-cuenta/`.

El libro diario mostró 25 comprobantes. Los libros y reportes consultados mostraron totales Debe y Haber de Bs 287.520,00.

### 4.3 Alcance aún pendiente

El avance formal es **6/38 casos J-07 completados**: J07-M5-01 a J07-M5-06. Las pruebas automatizadas y el recorrido HTTP de la sección 4 no sustituyen la ejecución de los pasos definidos en cada caso. Los resultados y evidencias se registran en la sección 10.3 de J-07.

| Módulo | Casos pendientes | Trabajo por ejecutar |
|---|---|---|
| 1. Inicio y administración | J07-M1-01 a J07-M1-08 | Probar los tres roles, autenticación, permisos, CRUD de usuarios, protección de la cuenta propia, dashboard con datos y sin datos e información de empresa. |
| 2. Plan de cuentas | J07-M2-01 a J07-M2-06 | Probar búsqueda y filtros, jerarquía, validaciones contables, edición, activación/desactivación y acceso de solo consulta. |
| 3. Comprobantes | J07-M3-01 a J07-M3-08 | Probar consulta, creación, cuadre, validación de líneas, confirmación, anulación, numeración y permisos de lectura/escritura. |
| 4. Libros contables | J07-M4-01 a J07-M4-05 | Probar periodos con/sin datos, mayor por cuenta, saldos, detalle y exportación PDF; justificar cualquier función no disponible. |
| 6. Estados financieros y reportes | J07-M6-01 a J07-M6-05 | Probar consistencia contra libros, balance general, resultados, filtros por periodo y exportación PDF. |

Los seis casos del módulo 5 se ejecutaron; el defecto visual K11-02 queda registrado para corrección y revalidación.

Registrar el resultado y la evidencia de cada caso en la sección 10.3 de J-07 al ejecutarlo. No deducir un resultado a partir de una ruta HTTP 200 ni de una prueba automatizada.

## 5. Registro local de defectos

| ID local | Módulo / caso relacionado | Severidad | Defecto y evidencia | Estado local | Issue de GitHub |
|---|---|---|---|---|---|
| K11-01 | Dashboard / J07-M1-04 | Media | La CSP bloquea el estilo en línea del contenedor del gráfico. Se observó el error de `style-src 'self'`; el contenedor tiene 150 px de alto aunque la plantilla define 300 px. Referencias: `templates/core/dashboard.html` y `core/middleware.py`. | Hallazgo local; pendiente de corregir y revalidar. | Pendiente de crear; no hay sesión de GitHub autorizada |
| K11-02 | Compras y POS / J07-M5-01, J07-M5-02 | Baja | Los importes se muestran con el prefijo duplicado, por ejemplo `Bs Bs 36,00` en Compras y `Bs Bs 58,00` en POS. `Contable.moneda` ya incluye `Bs ` y los módulos vuelven a anteponerlo. Referencias: `static/js/modulos/compras.js` y `static/js/modulos/pos.js`. Los importes guardados y mostrados en Cartera son correctos. | Hallazgo local; pendiente de corregir y revalidar. | Pendiente de crear; no hay sesión de GitHub autorizada |

**Reproducción de K11-01:** iniciar sesión, abrir `/` y revisar la consola del navegador y la altura del contenedor del gráfico. El estilo debe moverse a una hoja CSS externa para respetar la CSP.

**Reproducción de K11-02:** iniciar sesión en el entorno QA, abrir `/operaciones/compras/` o `/operaciones/pos/` y revisar cualquier total monetario. El símbolo `Bs` aparece dos veces aunque la cuenta de cartera asociada muestre el importe una sola vez.

## 6. Criterios de cierre

- Ejecutar y registrar todos los casos J-07 aplicables, incluyendo los resultados bloqueados o pendientes con su justificación.
- Adjuntar evidencia verificable y sin datos sensibles.
- Mantener cada defecto en este registro local hasta corregirlo y repetir la prueba.
- Si se requiere crear, actualizar o cerrar issues en GitHub, hacerlo allí con una sesión autorizada y registrar el enlace correspondiente en la tabla.
- Revalidar los defectos corregidos y actualizar el resultado del caso J-07 relacionado.

## 7. Referencias

- [J-07 — Casos de prueba funcionales](J-07-casos-prueba-funcionales.md)
- [J-05 — Caso contable de prueba](J-05-caso-contable-prueba.xlsx)
