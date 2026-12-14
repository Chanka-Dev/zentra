# J-08 — Índice propuesto del manual básico de usuario

**Proyecto:** Zentra (sistema web Contable)  
**Versión del índice:** 0.1  
**Fecha:** 14/12/2026  
**Responsable:** Jhoel Limber Apaza Astoraque  
**Estado:** Borrador para aprobación  
**Dependencia:** J-03 — Requerimientos funcionales

## Propósito de esta entrega

Proponer la estructura del manual básico de usuario y organizar los temas de sus seis módulos contables. Esta entrega define el índice; no representa todavía el manual completo ni afirma que todas las funciones estén publicadas.

## Índice

### 1. Información general

Nombre, proyecto, versión, fecha de elaboración, responsable y módulos cubiertos.

### 2. Objetivo del manual

Propósito del manual y tareas que podrá realizar el usuario al seguir sus procedimientos.

### 3. Alcance y perfiles de usuario

- Usuarios a quienes está dirigido.
- Descripción general de los perfiles `admin`, `contador` y `consulta`.
- Acciones permitidas según el perfil y las restricciones relevantes.

### 4. Requisitos previos

- Navegador web y dirección de acceso al sistema.
- Cuenta de usuario activa y permisos necesarios.
- Consideraciones básicas para iniciar sesión de forma segura.

### 5. Acceso, navegación y procedimientos por módulo

Cada procedimiento explicará su objetivo, perfil autorizado, requisitos previos, pasos, resultado esperado y mensajes de validación.

#### 5.1 Ingreso y navegación general

- Iniciar y cerrar sesión.
- Reconocer el menú, el panel de inicio y los elementos comunes de la interfaz.
- Buscar información y comprender las alertas o mensajes del sistema.

#### 5.2 Módulo 1 — Inicio y administración

- Consultar el panel de inicio.
- Administrar usuarios y perfiles, según los permisos disponibles.
- Consultar y mantener la información institucional cuando esa función esté disponible para el usuario.

#### 5.3 Módulo 2 — Plan de cuentas

- Consultar y buscar cuentas.
- Crear o editar una cuenta.
- Desactivar una cuenta y revisar su clasificación contable.

#### 5.4 Módulo 3 — Comprobantes contables

- Registrar un comprobante y sus líneas de Debe y Haber.
- Revisar el cuadre antes de confirmar.
- Consultar comprobantes y explicar la anulación controlada, si corresponde.

#### 5.5 Módulo 4 — Libros contables

- Consultar el libro diario por periodo.
- Consultar el libro mayor por cuenta.
- Interpretar movimientos y saldo acumulado.

#### 5.6 Módulo 5 — Cuentas por cobrar y pagar

- Consultar clientes y proveedores.
- Registrar y revisar cuentas por cobrar o pagar y sus vencimientos.
- Registrar cobros o pagos y consultar sus estados.

#### 5.7 Módulo 6 — Reportes

- Consultar el balance general y el estado de resultados.
- Revisar resúmenes de ingresos y gastos.
- Consultar reportes de comprobantes y movimientos por cuenta.

### 6. Capturas de pantalla

Capturas numeradas y legibles, vinculadas al paso correspondiente. Se evitará mostrar contraseñas o datos personales innecesarios.

### 7. Solución de problemas

| Problema o mensaje | Posible causa | Acción recomendada |
|---|---|---|
| No puede iniciar sesión | Credenciales incorrectas o cuenta inactiva | Verificar las credenciales y solicitar ayuda al administrador |
| No aparece una opción del menú | El perfil no tiene permiso para esa función | Confirmar el perfil asignado con el administrador |
| No se puede confirmar un comprobante | El Debe y el Haber no cuadran | Revisar los importes de las líneas |

### 8. Recomendaciones de uso

- Verificar fechas, cuentas e importes antes de guardar o confirmar operaciones.
- No compartir credenciales y cerrar la sesión al terminar.
- Informar errores con el módulo, la operación realizada y el mensaje mostrado, sin enviar contraseñas.

### 9. Historial de versiones

| Versión | Fecha | Descripción | Responsable |
|---|---|---|---|
| 0.1 | 14/12/2026 | Propuesta inicial del índice para revisión | Jhoel Limber Apaza Astoraque |

### 10. Observaciones y anexos

- Glosario breve de términos contables y de la interfaz.
- Tabla de perfiles y permisos que se confirmará con el sistema.
- Flujo general entre comprobantes, libros y reportes.
- Referencias a los requerimientos funcionales J-03 y a la plantilla de manuales del proyecto.

## Criterio para desarrollar el manual completo

Redactar los procedimientos y añadir capturas únicamente después de verificar cada flujo en la versión disponible del sistema. El índice queda pendiente de aprobación, según el criterio de cierre de J-08.
