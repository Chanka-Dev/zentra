# J-09 — Manual de usuario de Zentra Contable

- **Proyecto:** Zentra — Sistema web de gestión contable
- **Versión:** 1.0
- **Fecha de elaboración:** 19/12/2026
- **Responsable:** Jhoel Limber Apaza Astoraque
- **Dirigido a:** administradores, contadores y usuarios de consulta
**Base documental:** J-03 y funcionalidades integradas en `main` al 19/12/2026

> Las capturas de este manual se obtuvieron de una instalación local de demostración con registros ficticios. No son credenciales ni datos de producción.

## 1. Objetivo

Explicar cómo ingresar a Zentra, navegar por sus pantallas y utilizar las funciones disponibles para administrar la información institucional y de acceso, mantener el plan de cuentas, registrar comprobantes, consultar libros, controlar cartera, operar ventas/compras/inventario y consultar los reportes disponibles.

## 2. Alcance y disponibilidad

El manual describe la versión del repositorio `main` consultada el 19/12/2026. Las pantallas y permisos pueden cambiar al integrarse nuevas versiones.

| Área | Funciones descritas | Estado en la versión consultada |
|---|---|---|
| Inicio y administración | Acceso, dashboard, empresa, usuarios y roles | Disponible |
| Plan de cuentas | Consulta, búsqueda, filtros, alta, edición y cambio de estado | Disponible |
| Comprobantes | Consulta, registro, edición de borrador, confirmación y anulación | Disponible |
| Libros | Diario por periodo y mayor por cuenta/periodo | Disponible |
| Cartera | Clientes, proveedores, cuentas pendientes, vencimientos, cobros y pagos | Disponible |
| Operaciones | Punto de venta, compras, productos, lotes PEPS y Kardex | Disponible |
| Reportes | Consultas JSON de estados y movimientos | Endpoints disponibles; los accesos del menú están deshabilitados mientras se integra la interfaz visual |

El sistema usa Bolivianos (Bs). Los registros de demostración son de ejemplo y no deben confundirse con información contable oficial.

## 3. Requisitos previos

- Dirección del sistema proporcionada por el equipo responsable.
- Navegador web actualizado y conexión al entorno autorizado.
- Cuenta de usuario activa y credenciales personales.
- Rol adecuado para la operación. Las opciones de escritura solo aparecen para perfiles autorizados.

No existe una contraseña universal que deba compartirse. Si no tiene credenciales, solicite una cuenta al administrador.

## 4. Perfiles y permisos

| Perfil | Consulta | Operaciones de escritura |
|---|---|---|
| Administrador (`admin`) | Módulos permitidos | Puede administrar usuarios y operar los módulos |
| Contador (`contador`) | Módulos permitidos | Puede mantener empresa, cuentas, comprobantes, cartera y operaciones |
| Solo consulta (`consulta`) | Consulta de los módulos habilitados | No puede crear, editar, confirmar, anular ni registrar operaciones |

La administración de usuarios está reservada al administrador. La disponibilidad de algunas acciones también depende del estado del registro; por ejemplo, un comprobante confirmado ya no se edita como borrador.

## 5. Iniciar sesión y navegar

1. Abra la dirección entregada por el administrador.
2. Escriba su usuario y contraseña.
3. Seleccione **Ingresar**.
4. Compruebe que el encabezado muestre el usuario y el rol esperados.
5. Use el menú lateral **Dashboard**, **Empresa**, **Operaciones**, **Cartera**, **Contabilidad** o **Usuarios y permisos**, según sus permisos.
6. Para salir, utilice **Salir** o **Cerrar sesión**.

El menú se adapta al tamaño de pantalla: en una ventana estrecha, pulse **Mostrar menú** para abrir la navegación.

![Dashboard de Zentra con indicadores del plan de cuentas](capturas/J-09-01-dashboard.png)

### 5.1 Dashboard

El panel inicial presenta cuentas activas, cuentas activas que aceptan movimientos, cuentas inactivas, usuarios activos y un gráfico de cuentas activas por tipo. Los indicadores reflejan los registros del entorno; no son saldos financieros.

## 6. Módulo 1 — Inicio y administración

### 6.1 Información de la empresa

Disponible para `admin` y `contador`.

1. Abra **Empresa** en el menú.
2. Revise o complete razón social, nombre comercial, tipo de sociedad, NIT, actividad económica, dirección, teléfono, correo y representante legal.
3. Seleccione **Guardar información**.
4. Corrija los campos marcados si el sistema presenta errores y vuelva a guardar.

Use datos institucionales autorizados. El NIT es único y los campos requeridos deben completarse antes de guardar.

![Formulario de información institucional](capturas/J-09-02-empresa.png)

### 6.2 Usuarios y roles

Disponible solo para `admin`.

1. Abra **Usuarios y permisos**.
2. Seleccione **Nuevo usuario**.
3. Complete usuario, nombre, apellido, correo, rol y contraseña; confirme la contraseña.
4. Seleccione **Guardar**. Para una cuenta existente, use la acción de edición.
5. Para impedir nuevos accesos sin borrar el historial, cambie el estado del usuario a inactivo.

No se puede desactivar la propia cuenta administradora ni quitarse a uno mismo el rol de administrador. Use contraseñas individuales y no las incluya en capturas o comentarios.

## 7. Módulo 2 — Plan de cuentas

1. Abra **Contabilidad → Plan de cuentas**.
2. Busque en la tabla y, si hace falta, filtre por **Tipo de cuenta** o **Estado**.
3. Para crear una cuenta, seleccione **Nueva cuenta** y complete código, nombre, tipo, subtipo, nivel, cuenta padre, naturaleza y si acepta movimientos.
4. Seleccione **Guardar cuenta**. Si la jerarquía o los datos no corresponden, corrija los campos indicados.
5. Para modificar una cuenta, abra su acción de edición y guarde los cambios.
6. Para habilitar o deshabilitar una cuenta, use la acción de estado y confirme.

Las cuentas raíz no tienen padre y son nivel 1. Una cuenta hija debe usar el código y nivel correspondientes a su padre; una cuenta que acepta movimientos debe ser de detalle. No se puede desactivar una cuenta padre que tenga subcuentas activas. Desactivar conserva la cuenta y su historial.

![Listado y filtros del plan de cuentas](capturas/J-09-03-plan-cuentas.png)

## 8. Módulo 3 — Comprobantes contables

1. Abra **Contabilidad → Comprobantes**.
2. Use búsqueda, tipo, estado y fechas para localizar registros.
3. Para registrar uno, seleccione **Nuevo comprobante**.
4. Complete tipo, fecha, referencia opcional y concepto.
5. En **Detalle contable**, agregue al menos dos líneas. Seleccione cuentas de detalle activas y coloque el importe en Debe o Haber de cada línea, no en ambos lados.
6. Revise los totales y la diferencia. Solo se habilita el guardado cuando el comprobante cuadra (Debe = Haber).
7. Elija **Guardar borrador** para continuar revisándolo o **Guardar y confirmar** para contabilizarlo.
8. Abra un registro para consultar sus líneas y auditoría. Un borrador puede editarse o confirmarse. Un comprobante confirmado puede anularse con un motivo; la anulación queda registrada y no borra el comprobante.

Los números correlativos se asignan por tipo y gestión. Los borradores y anulados no deben considerarse comprobantes contabilizados para consultar libros y reportes. Revise fecha, cuenta, referencia e importes antes de confirmar: no podrá editar el comprobante confirmado.

![Listado de comprobantes y controles de consulta](capturas/J-09-04-comprobantes.png)

## 9. Módulo 4 — Libros contables

### 9.1 Libro diario

1. Abra **Contabilidad → Libro diario**.
2. Seleccione **Fecha desde** y **Fecha hasta**.
3. Pulse **Consultar**.
4. Revise la cantidad de comprobantes, totales Debe/Haber y el detalle por cuenta.

El diario reúne comprobantes confirmados del periodo inclusive. Los borradores y anulados no deben aparecer en los movimientos contabilizados.

![Consulta del libro diario con filtros de fecha](capturas/J-09-05-libro-diario.png)

### 9.2 Libro mayor

1. Abra **Contabilidad → Libro mayor**.
2. Seleccione una cuenta de detalle que acepte movimientos.
3. Ingrese el periodo y pulse **Consultar**.
4. Revise saldo anterior, movimientos, totales Debe/Haber, saldo acumulado y saldo final.

El saldo se calcula según la naturaleza de la cuenta: Debe menos Haber para cuentas deudoras y Haber menos Debe para cuentas acreedoras. Si no hay movimientos en el periodo, el saldo final conserva el saldo anterior.

![Consulta de movimientos y saldos en el libro mayor](capturas/J-09-06-libro-mayor.png)

## 10. Módulo 5 — Cuentas por cobrar y pagar

### 10.1 Clientes y proveedores

1. Abra **Cartera → Clientes y proveedores**.
2. Seleccione la pestaña **Clientes** o **Proveedores**.
3. Use **Nuevo cliente** o **Nuevo proveedor** y complete los datos solicitados.
4. Guarde. Para actualizar o desactivar un registro, utilice las acciones de su fila.

Los perfiles de consulta pueden revisar el directorio, pero no modificarlo.

![Directorio de clientes y proveedores](capturas/J-09-07-terceros.png)

### 10.2 Cuentas por cobrar/pagar y movimientos

1. Abra **Cartera → Cuentas por cobrar/pagar**.
2. Revise los indicadores de saldo pendiente, vencidas y cobros/pagos registrados. Puede filtrar por tipo y estado.
3. Seleccione **Nueva cuenta**.
4. Elija si se trata de una cuenta por cobrar o por pagar; complete número de documento, cliente o proveedor, fechas de emisión y vencimiento, monto total y descripción.
5. Guarde y confirme que aparezca en el listado con su saldo y estado.
6. Para registrar un cobro o pago, utilice la acción correspondiente de la cuenta, complete fecha, monto, método y referencia, y registre el movimiento.
7. Vuelva a consultar el saldo y el estado. Use **Anular** solo si corresponde y registre el motivo requerido.

Registre cobros en cuentas por cobrar y pagos en cuentas por pagar; no mezcle ambos tipos. Confirme el documento y el saldo antes de guardar.

![Cartera con saldos, vencimientos y filtros](capturas/J-09-08-cartera.png)

## 11. Módulo 6 — Reportes

El módulo **Reportes** ofrece cinco pantallas interactivas con tablas, filtros por fecha, gráficos **Chart.js** y vista de impresión (`static/css/reportes.css`), todas alimentadas directamente desde los comprobantes confirmados del sistema:

| Reporte | Ruta visual | Endpoint JSON |
|---|---|---|
| Balance general a una fecha de corte | `/reportes/balance-general/` | `/reportes/api/balance-general/?fecha=AAAA-MM-DD` |
| Estado de resultados para un periodo | `/reportes/estado-resultados/` | `/reportes/api/estado-resultados/?fecha_desde=AAAA-MM-DD&fecha_hasta=AAAA-MM-DD` |
| Reporte de comprobantes con filtros | `/reportes/comprobantes/` | `/reportes/api/comprobantes/` |
| Movimientos por cuenta | `/reportes/movimientos-cuenta/` | `/reportes/api/movimientos-cuenta/` |
| Resumen de ingresos y gastos | `/reportes/resumen-ingresos-gastos/` | `/reportes/api/resumen-ingresos-gastos/` |

1. Abra **Reportes** en el menú lateral y elija el reporte requerido.
2. Ajuste la fecha de corte o el periodo (**Fecha desde** / **Fecha hasta**) y los filtros opcionales (tipo, estado o cuenta).
3. Pulse **Consultar** para actualizar las tablas y gráficos sin recargar toda la página.
4. Utilice la impresión del navegador (`Ctrl+P`) cuando requiera respaldo físico o PDF; la hoja de estilos oculta el menú lateral y conserva el encabezado contable.

Las consultas utilizan únicamente registros confirmados. Fechas mal formadas o periodos invertidos devuelven un error controlado. El IUE que aparece en el estado de resultados es una estimación técnica del 25 % de la utilidad positiva antes de impuestos; valide cualquier tratamiento tributario con el profesional responsable antes de usarlo oficialmente.

![Reporte de Balance general](capturas/J-09-12-balance-general.png)

![Reporte de Estado de resultados](capturas/J-09-13-estado-resultados.png)

![Reporte de comprobantes](capturas/J-09-14-reporte-comprobantes.png)

![Reporte de movimientos por cuenta](capturas/J-09-15-movimientos-cuenta.png)

![Resumen de ingresos y gastos](capturas/J-09-16-resumen-ingresos-gastos.png)

## 12. Operaciones — Punto de venta (POS)

1. Abra **Operaciones → Punto de venta (POS)**.
2. Busque productos por código, nombre o categoría y agréguelos al detalle de venta.
3. Revise cantidades, precios y total.
4. Seleccione fecha, condición **Contado** o **Crédito**, cliente y método de pago.
5. Si corresponde, revise la opción **Con factura** y los importes fiscales mostrados.
6. Para ventas a crédito, asocie al cliente y defina el vencimiento requerido.
7. Seleccione **Confirmar venta y contabilizar**.
8. En **Historial de ventas**, consulte el registro, comprobante, costo PEPS y estado.

La venta descuenta existencias usando PEPS y genera su asiento contable. La opción de anulación requiere motivo y revierte las existencias a los lotes de origen, además de anular el comprobante relacionado. Verifique la operación antes de confirmarla.

![Pantalla de caja del punto de venta](capturas/J-09-11-pos.png)

## 13. Operaciones — Compras

1. Abra **Operaciones → Compras** y seleccione **Nueva compra**.
2. Elija proveedor, fecha, factura si la tiene y condición de pago.
3. Para una compra a crédito, complete el vencimiento; para pago al contado, indique método de pago.
4. Agregue productos, cantidades, costo bruto unitario y caducidad cuando corresponda.
5. Revise el neto a inventario, crédito fiscal IVA y total.
6. Deje activada la recepción inmediata solo si la mercadería se recibe y se contabiliza en ese momento; de lo contrario, guarde la compra pendiente.
7. Seleccione **Guardar compra**. Revise su estado en la tabla.
8. Para compras pendientes, use la acción de recepción cuando la mercadería llegue. Anule una compra únicamente con el motivo requerido.

Al recibir una compra, los productos ingresan en lotes PEPS. Las compras a crédito generan el registro por pagar asociado. Revise proveedor, factura, productos y cantidades antes de guardar.

![Listado y resumen de compras](capturas/J-09-10-compras.png)

## 14. Operaciones — Inventario y Kardex PEPS

### 14.1 Productos y existencias

1. Abra **Operaciones → Inventario y Kardex**.
2. En **Productos y Stock**, revise código, categoría, stock, precios y valor PEPS.
3. Para crear un producto, seleccione **Nuevo producto**, complete código, nombre, categoría, unidad, precios y stock mínimo, y guarde.
4. Para ingresar existencias, seleccione **Ingresar lote**, indique producto, cantidad, costo neto, fecha de ingreso y, si aplica, proveedor y caducidad.
5. Revise las alertas de bajo stock, productos próximos a vencer y vencidos.

### 14.2 Lotes, ajustes y mermas

- En **Lotes PEPS y Alertas**, filtre todos los lotes, los activos, los próximos a vencer o los vencidos.
- Use **Ajustar** para corregir la cantidad real del lote; indique siempre un motivo.
- Use **Registrar merma** solo para pérdidas reales; especifique cantidad y motivo. La merma reduce existencias y genera un comprobante contable de pérdida.

### 14.3 Kardex

Abra la pestaña **Kardex**, filtre por producto, tipo de movimiento y fechas y pulse **Filtrar**. El historial muestra entradas, salidas, ajustes, mermas y anulaciones, con cantidad, saldo de lote, costo y referencia.

![Inventario con productos, lotes y Kardex](capturas/J-09-09-inventario.png)

## 15. Solución de problemas

| Problema | Posible causa | Acción recomendada |
|---|---|---|
| No puede iniciar sesión | Usuario o contraseña incorrectos; cuenta inactiva | Verifique el usuario y solicite al administrador confirmar el estado. No envíe su contraseña. |
| No aparece una acción para crear o editar | Su rol es de solo consulta o no tiene permiso para esa operación | Confirme el rol y consulte al administrador. |
| La cuenta no aparece en comprobantes | Está inactiva o no acepta movimientos | Revise el estado, el subtipo y la jerarquía con el responsable contable. |
| No se habilita guardar/confirmar comprobante | Faltan líneas, hay cuentas no válidas o Debe y Haber no cuadran | Revise cada línea y la diferencia mostrada antes de guardar. |
| El libro o reporte no muestra un movimiento | El comprobante puede ser borrador, anulado o estar fuera del periodo | Confirme estado y rango de fechas. |
| No aparecen clientes/productos en una lista | No existen registros activos o el filtro limita los resultados | Limpie filtros y consulte el directorio correspondiente. |
| Una compra o venta no afecta existencias como esperaba | Compra pendiente de recepción, lote sin saldo o producto incorrecto | Revise el estado, el lote y la ficha del producto antes de repetir la operación. |
| El menú Reportes no abre una pantalla | La interfaz visual todavía no está habilitada en esta versión | Use los reportes solo mediante el flujo autorizado por soporte hasta que se integre la interfaz. |
| Se muestra un error de periodo | Fecha inválida o fecha inicial posterior a la final | Use formato de fecha válido y revise el orden del periodo. |

Si el problema continúa, informe el módulo, la hora, los pasos realizados y el mensaje exacto. Adjunte una captura sin contraseñas, tokens ni datos personales innecesarios.

## 16. Recomendaciones de uso

- Verifique siempre el entorno y la empresa antes de registrar operaciones.
- Revise documentos, fechas, cuentas, terceros, cantidades e importes antes de confirmar.
- Use borrador cuando necesite revisar un comprobante antes de contabilizarlo.
- No elimine ni duplique registros para corregir un movimiento; use el flujo de anulación y su motivo.
- Registre motivos claros para ajustes de stock, mermas y anulaciones.
- No comparta credenciales ni deje una sesión abierta en un equipo compartido.
- Utilice datos ficticios en demostraciones y bases de QA; mantenga las copias de seguridad según la política del equipo.

## 17. Historial de versiones

| Versión | Fecha | Descripción | Responsable |
|---|---|---|---|
| 1.0 | 19/12/2026 | Manual de usuario con capturas de la versión integrada en `main` | Jhoel Limber Apaza Astoraque |

## 18. Referencias y material del equipo

- [J-03 — Requerimientos funcionales](../requerimientos/J-03-requerimientos-funcionales.pdf).
- [J-08 — Índice aprobado/propuesto del manual](J-08-indice-manual-usuario.md).
- [F-06 — Libro diario](F-06-libro-diario-api.md) y [F-07 — Libro mayor](F-07-libro-mayor-api.md).
- [F-08 — Carga de datos contables de prueba](F-08-carga-datos-contables-prueba.md).
- [F-09 — Balance general y estado de resultados](F-09-reportes-contables-api.md) y [P-13 — Reportes de comprobantes y movimientos](P-13-reportes-comprobantes-movimientos-api.md).
- [README del proyecto](../../README.md), [plantilla de manuales](plantilla_manuales.md) y casos funcionales [J-07](../qa/J-07-casos-prueba-funcionales.md).
- Capturas tomadas de las pantallas implementadas por el equipo en **POS**, **Compras**, **Inventario/Kardex**, **Cartera**, **Contabilidad** e **Inicio**. Los nombres, flujos y límites descritos deben actualizarse cuando se integren cambios posteriores.
