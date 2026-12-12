# Manual técnico del backend por módulos

## 1. Información general

- **Nombre:** Manual técnico del backend por módulos
- **Proyecto:** Zentra / Contable
- **Versión:** 1.0
- **Fecha:** 11 de diciembre de 2026
- **Módulos cubiertos:** `core`, `cuentas`, `cartera`, `inventario` y `comprobantes`
- **Tipo de entrega:** API backend JSON; no incluye interfaz gráfica ni plantillas nuevas

## 2. Objetivo

Explicar qué funcionalidades de backend se implementaron y cómo se usan. El documento sirve como guía de consulta para comprender los endpoints, permisos, validaciones, operaciones de inventario y reglas contables.

## 3. Alcance

Se describen:

- Administración de usuarios y roles.
- Plan de cuentas.
- Clientes y proveedores.
- Productos, lotes, existencias y movimientos.
- Asientos contables, compras, ventas, categorías de gasto y gastos.
- Migraciones y pruebas relacionadas con estos cambios.

**Libros y reportes están fuera del alcance implementado.** No se añadieron vistas, plantillas ni JavaScript de interfaz para estos endpoints.

## 4. Requisitos previos

- Proyecto Django instalado con las dependencias de `requirements-dev.txt`.
- Variables de entorno configuradas según `.env.example`.
- Base de datos migrada con `python manage.py migrate`.
- Sesión iniciada con un usuario autorizado.
- Para solicitudes `POST`, enviar JSON y respetar la protección CSRF de Django.

## 5. Diseño común de las APIs

### 5.1 Rutas y permisos

Las rutas de cada aplicación se incluyen desde `config/urls.py`:

| Módulo | Prefijo |
|---|---|
| Usuarios | `/usuarios/` |
| Plan de cuentas | `/cuentas/` |
| Cartera | `/cartera/` |
| Inventario | `/inventario/` |
| Comprobantes | `/comprobantes/` |

En los módulos operativos, `admin` y `contador` pueden consultar y escribir; `consulta` tiene acceso de solo lectura. La administración de usuarios está restringida a `admin`.

Las operaciones de escritura usan `POST`. Las consultas y listados usan `GET`. No se exponen endpoints de borrado físico; los registros se desactivan, cancelan o anulan según su estado.

Código relacionado: [rutas principales](../../config/urls.py), [utilidades JSON](../../core/api.py), [DataTables](../../core/datatables.py) y [control de roles](../../core/mixins.py).

### 5.2 Formato de respuesta

Los endpoints JSON responden con una estructura de éxito como:

```json
{
  "ok": true,
  "data": {},
  "mensaje": "Operación completada."
}
```

Los errores siguen el formato:

```json
{
  "ok": false,
  "errores": {},
  "mensaje": "Revisa los datos ingresados."
}
```

Los listados compatibles con DataTables devuelven `draw`, `recordsTotal`, `recordsFiltered` y `data`. Aceptan parámetros de paginación, búsqueda y ordenamiento del lado del servidor.

### 5.3 Validación y atomicidad

- El cuerpo debe ser JSON válido y un objeto.
- Los errores de validación o reglas de negocio se informan al cliente; no se convierten silenciosamente en operaciones exitosas.
- Compras, ventas, gastos y asientos se guardan dentro de transacciones. Si falla una regla durante el proceso, los cambios parciales se revierten.
- Los importes se manejan con `Decimal` y se almacenan con campos decimales; no se usa `float` para cálculos monetarios.
- Las cantidades de inventario aceptan hasta tres decimales.

## 6. Funcionalidades por módulo

### 6.1 `core`: usuarios

| Método | Ruta | Función |
|---|---|---|
| `GET` | `/usuarios/datos/` | Lista y busca usuarios con DataTables. |
| `POST` | `/usuarios/crear/` | Crea un usuario validando sus datos y rol. |
| `POST` | `/usuarios/<id>/editar/` | Actualiza datos del usuario. |
| `POST` | `/usuarios/<id>/estado/` | Activa o desactiva la cuenta. |

Solo un administrador puede usar estas rutas. El sistema impide que el administrador se quite su propio rol de administrador o desactive su propio usuario.

### 6.2 `cuentas`: Plan de cuentas

| Método | Ruta | Función |
|---|---|---|
| `GET` | `/cuentas/plan-cuentas/datos/` | Lista, filtra y busca cuentas. |
| `GET` | `/cuentas/plan-cuentas/<id>/` | Devuelve el detalle de una cuenta. |
| `POST` | `/cuentas/plan-cuentas/crear/` | Crea una cuenta. |
| `POST` | `/cuentas/plan-cuentas/<id>/editar/` | Edita una cuenta. |
| `POST` | `/cuentas/plan-cuentas/<id>/estado/` | Activa o desactiva una cuenta. |

El formulario valida el código y la jerarquía: cuenta padre, nivel, subtipo y tipo deben concordar. Una cuenta que acepta movimientos no puede ser padre. También se restringe la desactivación de cuentas con subcuentas activas.

### 6.3 `cartera`: clientes y proveedores

Para clientes se ofrecen `/cartera/clientes/datos/`, `/cartera/clientes/crear/`, `/cartera/clientes/<id>/`, `/cartera/clientes/<id>/editar/` y `/cartera/clientes/<id>/estado/`. El mismo patrón se aplica bajo `/cartera/proveedores/`.

Los datos se validan con formularios Django. Los registros se desactivan cambiando su estado `activo`; no se borran. Las respuestas incluyen los datos identificativos y de contacto, y los listados permiten búsqueda y filtros.

Código relacionado: [formularios](../../cartera/forms.py), [vistas API](../../cartera/views.py) y [rutas](../../cartera/urls.py).

### 6.4 `inventario`: productos y existencias

| Método | Ruta | Función |
|---|---|---|
| `GET` | `/inventario/productos/datos/` | Lista productos con búsqueda y filtros. |
| `GET` | `/inventario/productos/<id>/` | Consulta un producto. |
| `POST` | `/inventario/productos/crear/` | Crea un producto. |
| `POST` | `/inventario/productos/<id>/editar/` | Edita un producto. |
| `POST` | `/inventario/productos/<id>/estado/` | Activa o desactiva un producto. |
| `GET` | `/inventario/stock/` | Consulta el inventario general. |
| `GET` | `/inventario/stock/bajo/` | Lista productos con stock bajo. |
| `GET` | `/inventario/stock/<producto_id>/` | Consulta el stock y lotes de un producto. |
| `POST` | `/inventario/lotes/ingreso/` | Registra una entrada y crea su lote. |
| `POST` | `/inventario/lotes/<lote_id>/ajustar/` | Ajusta la cantidad de un lote con motivo obligatorio. |
| `POST` | `/inventario/lotes/<lote_id>/merma/` | Registra como merma el stock restante de un lote. |
| `GET` | `/inventario/vencimientos/` | Consulta lotes próximos a vencer. |
| `GET` | `/inventario/movimientos/datos/` | Lista movimientos registrados. |

Cada ingreso crea un lote, registra un movimiento y recalcula el stock del producto. En el caso de productos perecederos se exige una fecha de caducidad o se calcula usando los días configurados en el producto.

Las salidas de venta aplican **PEPS**: consumen primero lotes más antiguos, priorizando la fecha de caducidad y excluyendo lotes vencidos. Cada salida queda vinculada a su lote y genera un movimiento negativo. Si no alcanza el stock, la venta falla y la transacción revierte los cambios.

No se permite desactivar un producto que todavía tenga stock disponible. El stock general y el detalle por producto no cuentan lotes vencidos como existencias disponibles.

Código relacionado: [vistas API](../../inventario/views.py), [servicio de inventario](../../inventario/services/inventario.py) y [rutas](../../inventario/urls.py).

### 6.5 `comprobantes`: asientos y operaciones

#### Asientos manuales

| Método | Ruta | Función |
|---|---|---|
| `GET` | `/comprobantes/asientos/datos/` | Lista asientos. |
| `GET` | `/comprobantes/asientos/<id>/` | Consulta asiento y partidas. |
| `POST` | `/comprobantes/asientos/crear/` | Crea un asiento en estado pendiente. |
| `POST` | `/comprobantes/asientos/<id>/editar/` | Reemplaza un borrador manual pendiente. |
| `POST` | `/comprobantes/asientos/<id>/contabilizar/` | Valida y contabiliza el asiento. |
| `POST` | `/comprobantes/asientos/<id>/anular/` | Anula lógicamente un borrador manual pendiente. |

Cada partida debe usar una cuenta activa que acepte movimientos, tener descripción y asignar el importe a un solo lado. Al contabilizar, el servidor valida que la suma del **Debe** sea igual a la del **Haber**. La edición crea un nuevo borrador y deja el borrador anterior como anulado, conservando el historial.

Ejemplo de cuerpo para crear un asiento pendiente. Sustituye `cuenta_id` por el identificador real de una cuenta activa que acepte movimientos; los identificadores pueden cambiar entre bases de datos.

```json
{
  "fecha": "2026-12-11",
  "tipo_asiento": "diario",
  "descripcion": "Registro de prueba",
  "detalles": [
    {
      "cuenta_id": 1,
      "debe": "100.00",
      "haber": "0.00",
      "descripcion": "Registro al debe"
    },
    {
      "cuenta_id": 2,
      "debe": "0.00",
      "haber": "100.00",
      "descripcion": "Registro al haber"
    }
  ]
}
```

#### Compras

| Método | Ruta | Función |
|---|---|---|
| `GET` | `/comprobantes/compras/datos/` | Lista compras con filtros. |
| `GET` | `/comprobantes/compras/<id>/` | Consulta compra y detalles. |
| `POST` | `/comprobantes/compras/crear/` | Crea una compra pendiente. |
| `POST` | `/comprobantes/compras/<id>/editar/` | Edita una compra pendiente. |
| `POST` | `/comprobantes/compras/<id>/recibir/` | Recibe la compra, registra stock y contabiliza. |
| `POST` | `/comprobantes/compras/<id>/cancelar/` | Cancela una compra pendiente. |

Para editar, la compra debe seguir pendiente y conservar el mismo número de líneas. La ruta de recepción:

1. Bloquea la compra y sus detalles para evitar recibirla dos veces.
2. Crea un lote y movimiento de entrada por cada detalle.
3. Vincula los lotes con las líneas de compra.
4. Cambia el estado a recibida y genera el asiento contable.

Todo el proceso es atómico. La compra usa su subtotal como inventario, el crédito fiscal como débito y el total como cuenta por pagar; los importes deben cuadrar. Solo se puede cancelar una compra pendiente.

Ejemplo simplificado de creación:

```json
{
  "proveedor_id": 1,
  "fecha": "2026-12-11",
  "numero_factura": "FAC-001",
  "impuestos": "13.00",
  "detalles": [
    {
      "producto_id": 1,
      "cantidad": "2.000",
      "costo_unitario": "50.00"
    }
  ]
}
```

Los identificadores `proveedor_id` y `producto_id` son ilustrativos: deben corresponder a registros existentes y activos.

Para recibirla, enviar `POST /comprobantes/compras/<id>/recibir/` con:

```json
{
  "fecha_recepcion": "2026-12-11",
  "caducidades": {
    "1": "2027-01-11"
  }
}
```

Las claves de `caducidades` son los identificadores reales de las líneas de compra devueltos en el detalle. El mapa es opcional si el producto ya tiene días de caducidad configurados.

#### Ventas

| Método | Ruta | Función |
|---|---|---|
| `GET` | `/comprobantes/ventas/datos/` | Lista ventas. |
| `GET` | `/comprobantes/ventas/<id>/` | Consulta venta y detalles por lote. |
| `POST` | `/comprobantes/ventas/crear/` | Registra venta, consume stock y contabiliza. |
| `POST` | `/comprobantes/ventas/<id>/anular/` | Anula la venta y repone stock. |

La creación registra la venta completa en una sola transacción. Valida productos, cantidades, precios, descuentos, cliente opcional y forma de pago; consume existencias por PEPS; guarda los detalles por lote y genera un asiento balanceado.

Para pagos en efectivo, el efectivo recibido debe cubrir el total y se calcula el cambio. Para tarjeta o transferencia no se envía `efectivo_recibido`; esos pagos se registran contra la cuenta bancaria prevista por el servicio contable.

Ejemplo:

```json
{
  "cliente_id": null,
  "tipo_comprobante": "factura",
  "tipo_pago": "efectivo",
  "efectivo_recibido": "250.00",
  "detalles": [
    {
      "producto_id": 1,
      "cantidad": "2.000",
      "precio_unitario": "100.00",
      "descuento_unitario": "0.00"
    }
  ]
}
```

El `producto_id` también es un identificador de ejemplo y debe reemplazarse por el de un producto activo con stock disponible.

El cálculo usa IVA de 13% y aplica IT de 3% al total calculado. Por ejemplo, para un subtotal de `97.00`, el cálculo produce IVA `12.61`, IT `3.39` y total `113.00`. Las cuentas configuradas en el producto se usan cuando corresponda; si no hay una cuenta específica se emplean las cuentas predeterminadas del servicio.

`POST /comprobantes/ventas/<id>/anular/` conserva la venta y su asiento, marca ambos como anulados y repone cantidades en los lotes originales. Si un lote ya venció, la cantidad restituida no se considera stock disponible.

#### Categorías y gastos operativos

| Método | Ruta | Función |
|---|---|---|
| `GET` | `/comprobantes/categorias-gasto/datos/` | Lista categorías. |
| `POST` | `/comprobantes/categorias-gasto/crear/` | Crea una categoría. |
| `POST` | `/comprobantes/categorias-gasto/<id>/editar/` | Edita una categoría. |
| `POST` | `/comprobantes/categorias-gasto/<id>/estado/` | Activa o desactiva una categoría. |
| `GET` | `/comprobantes/gastos/datos/` | Lista gastos y muestra su total filtrado. |
| `GET` | `/comprobantes/gastos/<id>/` | Consulta un gasto. |
| `POST` | `/comprobantes/gastos/crear/` | Crea un gasto pendiente. |
| `POST` | `/comprobantes/gastos/<id>/editar/` | Edita un gasto pendiente. |
| `POST` | `/comprobantes/gastos/<id>/pagar/` | Paga y contabiliza el gasto. |
| `POST` | `/comprobantes/gastos/<id>/cancelar/` | Cancela un gasto pendiente. |

La cuenta asociada a una categoría, cuando se asigna, debe ser activa, aceptar movimientos y ser de tipo gasto. Al pagar un gasto, se genera su asiento: débito a la cuenta de gasto configurada y crédito a caja. Los gastos pendientes se pueden cancelar lógicamente; los ya contabilizados no se eliminan.

Código relacionado: [API de comprobantes](../../comprobantes/views.py), [servicio contable](../../comprobantes/services/contabilidad.py), [operaciones](../../comprobantes/services/operaciones.py), [modelos](../../comprobantes/models.py) y [rutas](../../comprobantes/urls.py).

## 7. Migraciones y pruebas

Se añadieron migraciones para los modelos de cartera, inventario y comprobantes:

- `cartera`: `0001_initial` y `0002_alter_cliente_ci_alter_cliente_email_and_more`.
- `inventario`: `0001_initial` y `0002_remove_loteinventario_lote_stock_no_supera_inicial_and_more`.
- `comprobantes`: `0001_initial`, `0002_initial` y `0003_remove_detallecompra_detalle_compra_importes_no_negativos_and_more`.

Las pruebas nuevas de comprobantes verifican que:

- Una venta descuenta el lote por PEPS, crea un asiento balanceado y permite restituir stock al anularse.
- Una venta sin stock falla sin dejar una operación parcial.
- Recibir una compra crea el lote relacionado y un asiento balanceado.
- Un asiento pendiente desbalanceado no se puede contabilizar.

Comandos de validación para un entorno configurado:

```bash
ruff check .
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test
```

En la validación de esta entrega, Ruff y el chequeo de Django pasaron, no quedaron migraciones pendientes y pasaron las 28 pruebas. Las pruebas se ejecutaron con una configuración temporal de SQLite en memoria; esa configuración temporal se retiró y no forma parte del proyecto.

## 8. Solución de problemas

| Problema | Posible causa | Solución |
|---|---|---|
| HTTP `401` | No hay una sesión autenticada. | Iniciar sesión y repetir la solicitud. |
| HTTP `403` | El rol no tiene permiso para esa operación. | Usar una cuenta con el rol autorizado. |
| HTTP `400` | JSON, fecha, cantidad o importe inválidos. | Revisar el mensaje y el objeto `errores` de la respuesta. |
| HTTP `404` | No existe el registro indicado. | Confirmar el identificador de la ruta. |
| HTTP `409` | Estado incompatible, stock insuficiente o transición no permitida. | Revisar el estado actual y las reglas de la operación. |
| Una venta no se registra | Stock insuficiente, lote vencido o cuenta contable requerida ausente. | Verificar existencias disponibles y el plan de cuentas. |
| Una compra no se recibe | Compra ya recibida/cancelada o producto perecedero sin caducidad disponible. | Revisar estado, configuración de caducidad y fecha de recepción. |

## 9. Recomendaciones

- No enviar solicitudes de escritura sin sesión y token CSRF válidos.
- Enviar cantidades como cadenas decimales con hasta tres posiciones y dinero con dos posiciones.
- No modificar ni borrar registros contables directamente desde la base de datos.
- Crear las cuentas requeridas por el plan de cuentas antes de contabilizar operaciones.
- Probar en la base de datos local después de aplicar las migraciones, además de ejecutar la suite automatizada.

## 10. Historial de versiones

| Versión | Fecha | Descripción |
|---|---|---|
| 1.0 | 2026-12-11 | Documentación de las APIs backend y sus reglas de operación. |

## 11. Observaciones

Las rutas son APIs de sesión Django y no una API pública con tokens. Las respuestas DataTables tienen su propio formato. La documentación describe el backend implementado en este alcance; no implica que existan pantallas para operar estos endpoints ni que se hayan desarrollado los módulos de libros y reportes.
