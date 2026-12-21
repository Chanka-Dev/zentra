# J-11 — Guion de demostración y preguntas para la defensa

- **Proyecto:** Zentra / Contable — Sistema Web de Gestión Contable
- **Responsable de la entrega:** Jhoel Limber Apaza Astoraque
- **Sprint:** Sprint 3 — Reportes, QA y Entrega
- **Versión de referencia:** `v1.0.1`
- **Fecha:** 21/12/2026
- **Propósito:** preparar el recorrido de la demostración en vivo y el ensayo de defensa individual y grupal.

> Este documento es una guía para ensayar. No afirma que el ensayo o la defensa ya se hayan realizado. Los tiempos y turnos son una propuesta ajustable a la duración asignada por el docente.

## 1. Objetivo y alcance

Presentar un recorrido cronológico y verificable por el sistema: desde el acceso y el plan de cuentas hasta una operación comercial, su reflejo contable y los reportes. La defensa debe distinguir las funciones demostradas de las decisiones, resultados o límites que no estén respaldados por la versión entregada.

El guion toma como referencia la versión `v1.0.1` descrita en el [paquete de entrega J-12](../ENTREGA-8-ENTREGABLES-CHECKLIST.md), el [manual J-09](../manual/J-09-manual-usuario.md), la [guía grupal P-20](P-20-guia-defensa-pedro-y-ensayo.md) y la [guía individual K-14](K-14-defensa-individual-cristian.md).

## 2. Preparación antes del ensayo

- Confirmar con el equipo la duración, el orden de exposición, los nombres de quienes asistirán y qué partes presentará cada persona.
- Usar el entorno autorizado de demostración: `http://181.188.171.38/contable`. Comprobar previamente que esté disponible y corresponda a la versión que se va a defender.
- Iniciar sesión con cuentas personales autorizadas; no incluir contraseñas, tokens ni datos personales en diapositivas, grabaciones o capturas.
- Preparar datos de demostración ficticios y una copia restaurable. No crear ni anular comprobantes, ventas, cobros o pagos en una base compartida o de producción durante el ensayo.
- Abrir con antelación las pantallas necesarias: Dashboard, Plan de cuentas, Comprobantes, Libro diario, Libro mayor, Inventario, POS, Cartera y Reportes.
- Probar el recorrido completo en el equipo y navegador que se usarán. Revisar la resolución, la conexión, la sesión y la consola del navegador.
- Tener como respaldo las capturas ya versionadas en `docs/manual/capturas/` y `docs/qa/capturas/K-12/`. Si se usa una captura, presentarla como evidencia estática, no como interacción en vivo.
- Acordar una señal para cambiar al plan alternativo si falla la conexión, el servidor o una operación.

## 3. Guion cronológico para la exposición grupal

**Duración sugerida: 12–15 minutos, más preguntas.** El reparto de la última columna es orientativo y se basa en las responsabilidades registradas en las actas y guías existentes. Confirmar asistencia y autoría con el equipo; cada integrante debe explicar únicamente el trabajo que pueda sustentar.

| Tiempo | Responsable sugerido | Pantalla / acción | Mensaje y transición |
|---|---|---|---|
| 0:00–0:45 | Pedro (coordinación) | Portada y presentación del equipo | “Presentamos Zentra / Contable, un sistema web para apoyar la gestión contable y relacionar las operaciones comerciales con sus registros.” Indicar el objetivo de la exposición. |
| 0:45–1:45 | Jhoel (requerimientos y documentación) | Problema, alcance y usuarios | Resumir la necesidad atendida y los perfiles principales. Aclarar que el recorrido y la documentación corresponden a la versión identificada como `v1.0.1`. |
| 1:45–2:30 | Fabricio (backend) | Diagrama de clases y estructura del proyecto | Explicar brevemente la separación Django por aplicaciones y el flujo interfaz → vista/servicio → base de datos. No convertir la introducción en una lectura del código. |
| 2:30–3:30 | Pedro | Inicio de sesión y Dashboard | Entrar con una cuenta autorizada, mostrar el Dashboard y explicar que el menú y las acciones dependen del rol. No revelar credenciales. |
| 3:30–5:00 | Andy / Fabricio | Plan de cuentas y Comprobantes | Mostrar una cuenta de detalle y un comprobante confirmado de demostración. Explicar Debe/Haber y que el servidor rechaza comprobantes descuadrados; si se prueba el rechazo, hacerlo solo en una base desechable. |
| 5:00–6:00 | Andy / Fabricio | Libro diario y Libro mayor | Consultar el periodo y la cuenta correspondientes al comprobante preparado. Relacionar el asiento con los movimientos y el saldo mostrado. |
| 6:00–8:30 | Cecilia / Pedro | Inventario y POS (o Compras) | Con datos preparados, mostrar el producto/lote y una operación existente. Explicar el flujo operativo: existencias, comprobante automático y, si corresponde, cuenta por cobrar/pagar. No guardar una nueva operación en un entorno compartido. |
| 8:30–9:30 | Cristian | Cartera | Mostrar un cliente/proveedor y una cuenta de demostración; explicar saldo, vencimiento y el historial de cobros/pagos. Distinguir las cuentas creadas por Compra/POS de las altas manuales de Cartera. |
| 9:30–10:45 | Andy / Cecilia | Reportes | Consultar un reporte disponible y señalar sus filtros, tabla o gráfico. Explicar que los reportes financieros se basan en comprobantes confirmados y que las cifras mostradas dependen de los datos preparados. |
| 10:45–11:45 | Cristian | QA y evidencias | Resumir las pruebas y evidencias con el estado documentado en la entrega. Distinguir la suite automatizada de las pruebas manuales y no presentar una prueba planificada como ejecutada. |
| 11:45–12:30 | Jhoel / Pedro | Cierre | Resumir el valor del flujo integrado, mencionar una limitación real y abrir el espacio para preguntas. |

### Transiciones breves

- **Acceso → contabilidad:** “Con el rol correcto, pasamos de la información general a la estructura que permite registrar operaciones.”
- **Comprobante → libros:** “El comprobante confirmado es la base de los movimientos que consultaremos en los libros.”
- **Operaciones → Cartera:** “Cuando la operación genera una obligación, verificamos su saldo y su relación con el cliente o proveedor.”
- **Libros → Reportes:** “Los libros permiten revisar movimientos; los reportes resumen la información para un periodo o fecha.”
- **QA → cierre:** “La demostración muestra el flujo disponible y la evidencia registrada; ahora respondemos las preguntas sobre su diseño y sus límites.”

### Recorrido técnico principal

Usar una transacción existente del conjunto de demostración, no datos reales:

1. Identificar un producto con existencias y un movimiento preparado en Inventario/Kardex.
2. Abrir la venta o compra existente y mostrar su estado y detalle.
3. Seguir el comprobante contable asociado y comprobar que el total Debe coincide con el total Haber.
4. Si la operación fue a crédito, abrir la cuenta por cobrar o por pagar vinculada y mostrar el saldo.
5. Consultar el comprobante en el Libro diario y los movimientos pertinentes en el Libro mayor.
6. Abrir el reporte correspondiente al periodo y explicar que solo considera registros contabilizados según su regla.

Si no existe un registro apropiado o no se puede comprobar la relación en el entorno disponible, cambiar a capturas identificadas como evidencia o a una base de ensayo restaurable. No improvisar registros ni asegurar una relación que no se haya verificado.

## 4. Ensayo de defensa individual

Cada integrante prepara una intervención de **2–3 minutos** usando esta estructura:

1. **Contexto:** qué necesidad del proyecto cubre su aporte.
2. **Responsabilidad propia:** qué parte diseñó, implementó, documentó o verificó. Diferenciar su trabajo del trabajo del equipo.
3. **Decisión técnica:** explicar una regla, componente o decisión con un ejemplo concreto.
4. **Evidencia:** mostrar la pantalla, prueba, archivo o documento que respalda la explicación.
5. **Límite y aprendizaje:** reconocer una limitación real y qué mejora sería razonable después.

### Enfoques sugeridos por responsabilidad registrada

| Integrante | Enfoque para preparar | Evidencia sugerida |
|---|---|---|
| Pedro | Coordinación, integración, autenticación/roles, comprobantes, despliegue y operación. | Vista real del flujo y referencias en [P-20](P-20-guia-defensa-pedro-y-ensayo.md). |
| Andy | Interfaces de módulos, navegación, tablas y comportamiento de las pantallas que desarrolló. | Demostración de la pantalla correspondiente y sus solicitudes/respuestas. |
| Cecilia | Consistencia visual, estilos, impresión y presentación de interfaces. | Pantalla antes/después o vista de impresión disponible en la versión. |
| Fabricio | Reglas de negocio y servicios/API de los módulos backend que desarrolló. | Ejemplo de validación y prueba correspondiente; explicar el resultado en el servidor. |
| Cristian | Cartera y evidencias de QA/responsive que haya realizado. | Casos y capturas referenciados en [K-14](K-14-defensa-individual-cristian.md) y los documentos QA. |
| Jhoel | Requerimientos, caso contable, matriz QA, manual y trazabilidad documental de sus entregas. | [J-03](../requerimientos/J-03-requerimientos-funcionales.pdf), [J-05](../qa/J-05-caso-contable-prueba.xlsx), [J-07](../qa/J-07-casos-prueba-funcionales.md), [J-09](../manual/J-09-manual-usuario.md) y este guion J-11. |

Esta tabla es una guía de preparación basada en la documentación disponible, no una declaración exhaustiva de autoría. Antes del ensayo, cada integrante debe ajustar el enfoque a su contribución verificable.

## 5. Banco de preguntas probables

Las respuestas son puntos de partida: explicar con palabras propias y demostrar cuando sea posible.

### Proyecto y alcance

**¿Qué problema resuelve Zentra / Contable?**

Apoya la gestión de cuentas, comprobantes, libros, cartera, operaciones comerciales y reportes en una aplicación web integrada. Explicar el alcance real de la versión demostrada, no atribuirle funciones que no aparezcan en ella.

**¿Quiénes son sus usuarios?**

Los perfiles documentados son `admin`, `contador` y `consulta`. Las acciones de escritura y administración dependen del rol asignado.

**¿Por qué se eligió Django?**

La aplicación aprovecha el framework para rutas, vistas, autenticación, permisos, ORM y validación del servidor, organizando el sistema por módulos. Relacionar la respuesta con una parte concreta del proyecto.

**¿Qué diferencia hay entre el prototipo y el sistema implementado?**

El prototipo comunica la propuesta de interfaz; la aplicación de `main`/`v1.0.1` contiene las pantallas y flujos efectivamente integrados. Para una pantalla no disponible, mostrar el prototipo claramente etiquetado y no presentarlo como función operativa.

### Contabilidad y datos

**¿Cómo evita el sistema guardar un comprobante descuadrado?**

El servidor vuelve a validar las líneas y exige que el total Debe sea igual al total Haber antes de confirmar. La transacción protege la operación frente a errores durante el guardado; la interfaz también muestra el cuadre, pero no sustituye la validación del backend.

**¿Por qué usar `Decimal` en vez de `float` para importes?**

Los importes monetarios requieren precisión decimal fija. El proyecto utiliza campos decimales y reglas de redondeo del lado servidor para evitar errores de representación binaria de `float`.

**¿Qué diferencia hay entre Libro diario y Libro mayor?**

El diario presenta comprobantes y líneas por periodo; el mayor organiza los movimientos por cuenta y calcula saldos de acuerdo con su naturaleza.

**¿De dónde salen los reportes financieros?**

De las operaciones contabilizadas disponibles para el filtro consultado. El periodo y el estado de los registros afectan el resultado; los borradores no se deben explicar como movimientos confirmados.

**¿El IUE calculado es una liquidación tributaria oficial?**

No. El manual describe el IUE mostrado como una estimación técnica del 25 % de la utilidad positiva antes de impuestos. Debe validarse con un profesional antes de cualquier uso tributario oficial.

### Integración de operaciones

**¿Cómo se relacionan una venta o compra con contabilidad e inventario?**

Los servicios de operación coordinan sus efectos de acuerdo con el flujo: movimiento de existencias/Kardex, comprobante y, si se opera a crédito, la obligación relacionada en Cartera. Demostrar una transacción preparada y no generalizar más allá de lo que muestra la evidencia.

**¿Qué significa PEPS?**

Primero en entrar, primero en salir: para el costo de salida se consumen primero los lotes más antiguos según la regla implementada. El Kardex permite revisar los movimientos y costos asociados.

**¿Cómo se controla una cuenta por cobrar o pagar?**

Se vincula al cliente o proveedor correspondiente y conserva monto, saldo, vencimiento, estado e historial de movimientos. Un abono parcial reduce el saldo; un pago total lo lleva a cero.

**¿Crear una cuenta manual en Cartera genera automáticamente un asiento?**

No necesariamente. El manual diferencia el alta manual de Cartera de las compras y ventas operativas, que siguen su propio flujo de integración contable. Explicar el caso mostrado sin confundir ambas acciones.

### Seguridad, calidad y trabajo en equipo

**¿Qué ocurre si alguien altera la solicitud desde el navegador?**

El backend vuelve a validar los datos, permisos y reglas del dominio. Ocultar un botón en la interfaz no es una medida de autorización suficiente.

**¿Qué protecciones se deben mencionar?**

Autenticación, control de roles en las vistas, protección CSRF para solicitudes de escritura y validaciones del servidor. Mencionar solo controles que se puedan ubicar o demostrar en la versión.

**¿Qué pruebas se ejecutaron?**

La checklist J-12 registra para `v1.0.1` una suite Django de 104/104 y Ruff limpio. Separar ese resultado registrado de las pruebas manuales; consultar los documentos K-11/K-13 para indicar su estado sin declarar como ejecutados los casos pendientes.

**¿Cómo se organizó el trabajo del equipo?**

Se dividió por responsabilidades, se integró mediante ramas y pull requests revisables y se documentaron las entregas. Dar ejemplos del historial del repositorio y no atribuirse el trabajo de otra persona.

**¿Qué limitaciones reconocen?**

Responder con el estado observado: dependencias del entorno de demostración, necesidad de usar datos preparados, alcance de las pruebas manuales, o cualquier defecto realmente abierto. No decir que un defecto está corregido sin consultar la evidencia de la versión defendida.

**¿Qué harían después de la entrega?**

Priorizar mejoras respaldadas por comentarios del docente/usuarios y hallazgos de QA; por ejemplo, ampliar pruebas de aceptación, accesibilidad y reportes. Presentarlas como propuestas, no como compromisos ya implementados.

## 6. Contingencias durante la demostración

| Situación | Respuesta |
|---|---|
| El entorno no carga o se pierde la conexión | Informar la incidencia y pasar a las capturas/documentación versionadas. No simular una interacción en vivo. |
| La cuenta no tiene permisos para una acción | No compartir otra contraseña ni intentar eludir permisos. Explicar el rol requerido y continuar con una cuenta de ensayo autorizada o evidencia aprobada. |
| Una operación no produce el resultado esperado | Detener esa acción, registrar qué ocurrió y explicar solo lo que esté comprobado. No borrar el registro para ocultar el fallo. |
| El tiempo se reduce | Omitir el flujo secundario de Compras o POS y conservar el hilo principal comprobante → libros → reporte. |
| Se pregunta por una función fuera del alcance | Distinguirla del alcance entregado y anotarla como posible trabajo futuro. |

## 7. Lista de comprobación del ensayo

- [ ] Se confirmó duración, asistentes, roles de exposición y autoría de cada parte.
- [ ] El sistema y la cuenta de demostración fueron probados en el equipo de exposición.
- [ ] Los registros del flujo principal están preparados y son ficticios/restaurables.
- [ ] Se comprobó el enlace entre operación, comprobante, Cartera, libros y reporte cuando aplique.
- [ ] No se expondrán contraseñas, datos reales ni pantallas con información sensible.
- [ ] Cada integrante puede explicar su responsabilidad y contestar una pregunta técnica de su área.
- [ ] Las capturas de respaldo están accesibles y se identificarán como capturas.
- [ ] Se ensayó la transición al plan alternativo y el cierre dentro del tiempo.
- [ ] Después del ensayo se registrarán resultados reales y ajustes acordados; este guion por sí solo no acredita que el ensayo haya ocurrido.

## 8. Referencias del repositorio

- [Checklist del paquete de entrega J-12](../ENTREGA-8-ENTREGABLES-CHECKLIST.md)
- [Manual de usuario J-09](../manual/J-09-manual-usuario.md)
- [Guía grupal P-20](P-20-guia-defensa-pedro-y-ensayo.md)
- [Guía individual K-14](K-14-defensa-individual-cristian.md)
- [Regresión final K-13](../qa/K-13-regresion-final-antes-entrega.md)
- [Casos funcionales J-07](../qa/J-07-casos-prueba-funcionales.md)
- [Acta de cierre de Sprint 2](../actas/acta-sprint-2-final.md)
- [README del proyecto](../../README.md)
