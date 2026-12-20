# K-14 — Defensa individual de Cristian

- **Proyecto:** Zentra / Contable — Sistema Web de Gestión Contable
- **Tema:** prototipo navegable, Cartera y evidencia de QA
- **Versión de referencia:** `v1.0` (`main`, `e57ff51`)
- **Duración sugerida:** 3–4 minutos de explicación y 3 minutos de demostración
- **Estado:** Guion preparado; ensayo y enlace al Figma compartido pendientes de confirmar

## 1. Mensaje principal

Presentar el sistema como un prototipo web navegable que conecta clientes y proveedores con obligaciones por cobrar y pagar. Explicar cómo la interfaz usa AJAX/JSON para consultar y actualizar datos sin recargar la página, cómo el backend protege los saldos y estados, y qué demuestran las pruebas QA. Distinguir siempre la suite automatizada aprobada de los casos funcionales y defectos que todavía están abiertos.

El acta de Sprint 1 registra que Cristian participó en el Figma compartido y los mockups de los módulos 1 al 4 ([acta de Sprint 1](../actas/acta-sprint-1-final.md)). El enlace del Figma no aparece en esta copia del repositorio; usar el vínculo del equipo en la defensa, sin inventar uno. La aplicación local navegable está en `http://127.0.0.1:8001/`.

## 2. Guion oral sugerido

> “Voy a mostrar Zentra como un prototipo navegable de gestión contable. La navegación por módulos permite seguir el flujo desde los terceros —clientes y proveedores— hasta Cartera, donde se controlan las cuentas pendientes, los vencimientos y los cobros o pagos.
>
> En Cartera separamos la cuenta por cobrar, vinculada a un cliente, de la cuenta por pagar, vinculada a un proveedor. Los importes se manejan con `DecimalField` a dos decimales. Al registrar un movimiento, el servidor valida que sea positivo, que no exceda el saldo pendiente y que la cuenta no esté pagada ni anulada. Dentro de una transacción bloquea la cuenta, guarda el movimiento, recalcula el saldo y cambia el estado a parcial o pagado.
>
> La pantalla usa tablas y formularios modales. JavaScript envía JSON por AJAX con el token CSRF; cuando el servidor confirma la operación, la tabla y los indicadores se actualizan sin recargar toda la página. Los permisos y las validaciones se vuelven a comprobar en Django: ocultar un botón no reemplaza la autorización del endpoint.
>
> En QA, la suite completa aprobó 102 pruebas y los flujos de compra y POS se contrastaron con Cartera, el Libro diario y los reportes. Eso no significa que todo el cierre esté terminado: siguen pendientes casos formales de J-07 y hay defectos visuales registrados en K-11 y K-12. Presento esos límites junto con la evidencia, no como funciones ya corregidas.”

## 3. Demostración navegable

Usar una base de demostración aislada. Para demostrar la actualización parcial y total, preparar una copia desechable o restaurable; no registrar movimientos de demostración sobre datos compartidos o de producción.

| Paso | Pantalla / acción | Qué explicar |
|---|---|---|
| 1 | Iniciar sesión y recorrer el menú por rol | La aplicación es una navegación real entre módulos; el contenido del menú depende del rol. No exponer credenciales en capturas. |
| 2 | **Cartera → Clientes y proveedores** | Cambiar entre pestañas; explicar búsqueda y listado JSON, y cómo el modal permite crear, editar o activar/desactivar terceros. Mostrar validación de código duplicado si se cuenta con una base descartable. |
| 3 | **Cartera → Cuentas por cobrar y pagar** | Mostrar filtros por tipo/estado, indicadores de saldos y vencidas, y el detalle/historial. Una CxC corresponde a un cliente; una CxP corresponde a un proveedor. |
| 4 | En base descartable, crear una obligación de Bs 1.000, registrar Bs 400 y luego Bs 600 | Tras el primer movimiento debe quedar saldo Bs 600 y estado parcial; tras el segundo, saldo cero y estado pagado. El caso automatizado también comprueba que un sobrepago se rechaza. |
| 5 | Mostrar el historial y los indicadores actualizados | El movimiento conserva fecha, importe, método, referencia y usuario que lo registró. La tabla se vuelve a consultar mediante AJAX. |
| 6 | Mostrar QA y el recorrido enlazado | Usar los registros de `K-13`: compra `COMP-2026-00003` → CxP `CXP-COMP-2026-00003` → comprobante `TRA-2026-00006`; venta `VTA-2026-00003` → CxC `CXC-VTA-2026-00003` → comprobante `TRA-2026-00007`. |

Evidencia visual disponible en el manual:

![Directorio de clientes y proveedores](../manual/capturas/J-09-07-terceros.png)

![Cartera con saldos, vencimientos y filtros](../manual/capturas/J-09-08-cartera.png)

## 4. Cómo explicar AJAX y la arquitectura

1. `terceros.html` y `cuentas.html` publican las rutas de sus endpoints en atributos `data-*`; los scripts JavaScript no duplican las rutas.
2. `terceros.js` y `cartera.js` usan `window.Contable.tabla` para cargar y filtrar los listados. Los formularios envían JSON con `window.Contable.enviarJSON`.
3. `contable.js` añade `X-CSRFToken` en solicitudes de escritura del mismo origen, deshabilita temporalmente el botón y centraliza el manejo de errores.
4. Django expone endpoints de lectura y escritura en `cartera/urls.py`. Las vistas limitan los métodos (`GET`/`POST`), verifican rol, validan los datos y responden JSON con códigos HTTP y errores por campo.
5. `cartera/services.py` contiene la lógica de dominio para crear cuentas y registrar movimientos. Los servicios no dependen de la interfaz y vuelven a validar importes y relaciones antes de guardar.

Ejemplos de endpoints del módulo:

| Acción | Ruta | Respuesta típica |
|---|---|---|
| Cargar clientes/proveedores | `GET /cartera/api/clientes/datatable/`, `GET /cartera/api/proveedores/datatable/` | JSON para la tabla |
| Crear tercero | `POST /cartera/api/clientes/crear/`, `POST /cartera/api/proveedores/crear/` | `201`; datos inválidos: `400` con errores por campo |
| Consultar obligaciones | `GET /cartera/api/cuentas/datatable/` | JSON filtrado, filas y resumen de saldos |
| Crear una cuenta manual | `POST /cartera/api/cuentas/crear/` | `201`; validación rechazada: `400` |
| Consultar detalle e historial | `GET /cartera/api/cuentas/<id>/` | JSON con cuenta y movimientos |
| Registrar cobro o pago | `POST /cartera/api/cuentas/<id>/movimientos/` | `201`; error de dominio o sobrepago: `400` |

| Concepto | Explicación técnica | Archivo |
|---|---|---|
| Terceros | `Cliente` y `Proveedor` se mantienen por separado; códigos únicos y datos de contacto. | [`models.py`](../../cartera/models.py) |
| Cuenta y movimiento | Cuenta con total, pagado, saldo, fechas, tercero y estado; movimiento con importe, método, referencia y responsable. | [`models.py`](../../cartera/models.py) |
| Integridad | Importes `Decimal`; constraints para montos positivos/no negativos y coherencia entre tipo de cuenta y cliente/proveedor. | [`models.py`](../../cartera/models.py) |
| Reglas de negocio | Validación de fechas/montos; transacciones atómicas y `select_for_update()` al registrar movimientos o anular. | [`services.py`](../../cartera/services.py) |
| AJAX/JSON y permisos | Serialización, endpoints, validación de rol y códigos de respuesta. | [`views.py`](../../cartera/views.py) · [`urls.py`](../../cartera/urls.py) |
| JavaScript | Formularios, tablas, respuestas, toasts y recarga de datos sin recargar la página. | [`terceros.js`](../../static/js/modulos/terceros.js) · [`cartera.js`](../../static/js/modulos/cartera.js) · [`contable.js`](../../static/js/contable.js) |
| Interfaz | Pestañas, tablas, filtros, modales y formularios. | [`terceros.html`](../../templates/cartera/terceros.html) · [`cuentas.html`](../../templates/cartera/cuentas.html) |

### Reglas que conviene explicar con precisión

- Los roles `admin` y `contador` pueden escribir; `admin`, `contador` y `consulta` pueden leer. Los endpoints vuelven a aplicar estos permisos.
- El saldo se calcula desde `monto_total - monto_pagado`; un pago parcial deja el estado parcial y al llegar a cero pasa a pagada.
- Una cuenta anulada o pagada no admite nuevos movimientos. No se permite sobrepagar ni anular una cuenta con movimientos registrados.
- La fecha de vencimiento se presenta como vencida si la cuenta está pendiente/parcial y su fecha ya pasó; “vencida” se calcula para la presentación, no sustituye los estados persistidos.
- Una cuenta creada manualmente en Cartera no crea por sí sola un asiento contable. Las compras y ventas operativas generan sus propios comprobantes y pueden crear la CxP/CxC relacionada; los movimientos manuales de Cartera actualizan su historial y saldo.

## 5. Qué evidencia QA presentar

### Pruebas automatizadas del módulo

En [`cartera/tests.py`](../../cartera/tests.py) se pueden mostrar estos casos:

- `test_crud_clientes_y_proveedores_y_toggle_estado`: alta, duplicado, edición, cambio de estado y consulta de listados.
- `test_cuentas_cartera_cobros_parciales_sobrepago_y_anulacion`: cobro parcial/total, rechazo de sobrepago, bloqueo de anulación con movimientos e historial.
- `test_permisos_rol_consulta_y_vistas_html`: lectura para consulta y rechazo de escritura con HTTP 403.
- `test_comando_datos_cartera_prueba_es_idempotente`: ejecutar la carga de prueba dos veces sin duplicar registros.

### Resultado global vigente

- La ejecución registrada en [K-13](../qa/K-13-regresion-final-antes-entrega.md) aprobó **102/102** pruebas Django; Ruff pasó y `makemigrations --check --dry-run` no encontró cambios.
- En la base QA se contrastaron los enlaces compra → CxP → comprobante y venta POS → CxC → comprobante; el Libro diario y los reportes presentaron totales consistentes.
- J-07 todavía registra **6/38** casos funcionales completados; la suite automatizada no reemplaza esos casos manuales.
- Permanecen abiertos K11-01 (CSP/estilo del gráfico), K11-02 (prefijo `Bs` duplicado en Compras y POS) y AV-01 (cierre del menú responsive). K-12 sigue preliminar y pendiente de revisión de Andy.

Comandos de validación que se pueden mencionar:

```powershell
$env:DB_PORT='5434'
.\.venv\Scripts\python.exe manage.py test --verbosity 1
.\.venv\Scripts\ruff.exe check .
.\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run
```

## 6. Preguntas posibles del jurado

**¿Por qué usar AJAX en Cartera?**

Para enviar y recibir datos JSON y actualizar la tabla, los indicadores y el historial sin reconstruir toda la página. La validación y el guardado siguen ocurriendo en el servidor.

**¿Cómo evitan que dos cobros simultáneos dejen un saldo incorrecto?**

El servicio abre una transacción y bloquea la fila de la cuenta con `select_for_update()` antes de comprobar el saldo y guardar el movimiento.

**¿Cómo controlan la precisión del dinero?**

Se usan `DecimalField(max_digits=14, decimal_places=2)` y `Decimal`; el backend exige importes positivos y rechaza el sobrepago.

**¿Qué ocurre con un cobro parcial y uno total?**

Se incrementa el monto pagado y se recalcula el saldo. Si aún queda saldo, la cuenta queda parcial; si llega a cero, queda pagada.

**¿Cartera crea el asiento contable al registrar un cobro o una cuenta manual?**

No por sí sola. Cartera registra el movimiento y actualiza la obligación. Las operaciones de Compra/POS generan comprobantes desde sus propios servicios; se debe distinguir esa integración del alta manual de Cartera.

**¿El proyecto está completamente aprobado para entrega?**

La suite automatizada está verde, pero no se deben ocultar los límites: J-07 tiene 6/38 casos formales y K11-01, K11-02 y AV-01 siguen abiertos. K-13 no se declaró cerrada.

## 7. Lista de comprobación antes de exponer

- [ ] Confirmar que el servidor QA y el usuario de demostración funcionan; no incluir credenciales en diapositivas ni capturas.
- [ ] Abrir previamente las pantallas necesarias y probar el flujo con una base de demostración restaurable.
- [ ] Tener disponible el Figma compartido por el equipo; su enlace no está en esta copia del repositorio.
- [ ] No registrar movimientos de cobro/pago sobre datos reales o compartidos durante la demostración.
- [ ] Presentar los resultados y defectos QA con su estado real, sin decir que los hallazgos abiertos ya se corrigieron.
- [ ] Ensayar la explicación en voz alta y confirmar con el equipo el reparto de autoría de cada componente que se vaya a atribuir personalmente.
