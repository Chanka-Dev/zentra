# F-07 — Backend JSON del Libro mayor

Consulta los movimientos contabilizados de una cuenta en un periodo y calcula el saldo anterior,
el saldo acumulado por movimiento y el saldo final, respetando la naturaleza de la cuenta.

## Qué se implementó

- Se agregó la ruta `api/mayor/` en [`libros/urls.py`](../../libros/urls.py), atendida por
  `mayor_json` en [`libros/views.py`](../../libros/views.py).
- El endpoint obtiene los importes desde las líneas de comprobantes y los datos del comprobante
  asociado. No modifica registros ni requiere migraciones.
- Requiere una cuenta de detalle que acepte movimientos. Solo incluye comprobantes confirmados y
  ordena los movimientos por fecha, correlativo del comprobante y orden de línea.
- Calcula el saldo anterior con los movimientos confirmados previos al inicio del periodo. Luego
  acumula cada movimiento del periodo; el saldo de una cuenta deudora es Debe menos Haber y el de
  una acreedora es Haber menos Debe.
- Devuelve los movimientos, el saldo anterior, los totales Debe/Haber y el saldo final en JSON.
  Los importes se serializan como cadenas con dos decimales para evitar pérdida de precisión.
- Se añadieron pruebas de filtrado por cuenta y periodo, exclusión de borradores, saldo anterior,
  saldos de cuentas deudoras y acreedoras, y rechazo de cuentas inválidas o agrupadoras en
  [`libros/tests.py`](../../libros/tests.py).

## Referencia funcional

Se tomó como referencia el Libro Mayor de `superorganico`: selección de cuenta y periodo,
movimientos contabilizados, orden cronológico, totales Debe/Haber y saldo calculado según la
naturaleza de la cuenta. La implementación de Zentra conserva esos comportamientos, pero los
expone como una API JSON autenticada de Django.

Hay una diferencia intencional en el cálculo: la referencia de `superorganico` inicia el saldo en
cero para los movimientos del periodo. Zentra calcula además `saldo_anterior` con los movimientos
confirmados previos a `fecha_desde`, como requiere el mockup del módulo; el cliente debe mostrar
ese saldo inicial y continuar desde él al presentar las filas del periodo.

## Comportamiento esperado

1. El usuario autenticado envía `cuenta_id`; puede incluir `fecha_desde` y `fecha_hasta`.
2. Si no envía fechas, se usa el mes actual en la zona horaria del proyecto. Las fechas indicadas
   son inclusivas. Una fecha mal formada, un periodo invertido o una cuenta inválida produce una
   respuesta `400` con errores en JSON.
3. La respuesta incluye únicamente los movimientos de esa cuenta y periodo que pertenecen a
   comprobantes confirmados. Los borradores y anulados no afectan los saldos.
4. `saldo_anterior` representa los movimientos confirmados de la cuenta anteriores al periodo.
   Cada elemento de `data` contiene `saldo_acumulado` después de aplicar su Debe/Haber.
5. Si el periodo no tiene movimientos, `data` es una lista vacía, los totales del periodo son
   `0.00` y `saldo_final` coincide con `saldo_anterior`.

## Endpoint

```http
GET /libros/api/mayor/?cuenta_id=ID&fecha_desde=YYYY-MM-DD&fecha_hasta=YYYY-MM-DD
```

`cuenta_id` es obligatorio y debe identificar una cuenta que acepte movimientos. Las fechas son
opcionales; si se omiten, se consulta el mes actual en la zona horaria configurada en Django
(`America/La_Paz`). La fecha inicial y final son inclusivas. Si una fecha tiene formato inválido,
el periodo no es válido o la cuenta no acepta movimientos, el endpoint responde `400` con los
errores en JSON.

Solo se consideran comprobantes confirmados. El saldo anterior incluye los movimientos confirmados
de esa cuenta anteriores a `fecha_desde`; cada saldo acumulado agrega el movimiento correspondiente
en orden cronológico. Para cuentas de naturaleza deudora el saldo se calcula como Debe menos Haber;
para cuentas acreedoras, como Haber menos Debe. Los roles `admin`, `contador` y `consulta` pueden
consultar el endpoint autenticados. Es de solo lectura.

### Ejemplo de respuesta

```json
{
  "ok": true,
  "cuenta": {
    "id": 1,
    "codigo": "1.1.01",
    "nombre": "Caja",
    "naturaleza": "deudora"
  },
  "periodo": {
    "fecha_desde": "2026-12-01",
    "fecha_hasta": "2026-12-31"
  },
  "saldo_anterior": "100.00",
  "data": [
    {
      "id": 4,
      "fecha": "2026-12-10",
      "comprobante_id": 2,
      "comprobante_numero": "ING-2026-00002",
      "concepto": "Cobro de servicios",
      "referencia": "FAC-002",
      "descripcion": "Ingreso a caja",
      "debe": "125.50",
      "haber": "0.00",
      "saldo_acumulado": "225.50"
    }
  ],
  "totales": {
    "movimientos": 1,
    "total_debe": "125.50",
    "total_haber": "0.00",
    "saldo_final": "225.50"
  },
  "mensaje": ""
}
```

## Ejecución local

Desde `zentra/`, inicia el servidor Django y, con una sesión autenticada, consulta el endpoint:

```text
http://127.0.0.1:8000/libros/api/mayor/?cuenta_id=1&fecha_desde=2026-12-01&fecha_hasta=2026-12-31
```

Para ejecutar las pruebas específicas de los libros:

```bash
python manage.py test libros.tests
```
