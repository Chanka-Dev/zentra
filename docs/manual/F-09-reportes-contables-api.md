# F-09 — Backend JSON del Balance general y Estado de resultados

Implementa dos consultas contables de solo lectura basadas en las líneas de comprobantes
confirmados. Se usan cuentas de detalle y los importes se serializan como cadenas con dos
decimales para preservar su precisión.

## Endpoints

### Balance general

```http
GET /reportes/api/balance-general/?fecha=YYYY-MM-DD
```

`fecha` es opcional; si se omite, se usa la fecha local actual del proyecto. El balance considera
los movimientos confirmados desde el inicio de los registros hasta la fecha de corte inclusive.
Las cuentas se agrupan por activo, pasivo y patrimonio. El saldo se calcula según la naturaleza:
Debe menos Haber para cuentas deudoras y Haber menos Debe para cuentas acreedoras. Las cuentas
sin saldo se omiten.

El resultado del ejercicio es el total acumulado de ingresos menos gastos hasta la fecha de corte.
`balance_verificacion` indica si el total activo coincide con pasivo más patrimonio y resultado
(tolerancia de un centavo).

Respuesta de ejemplo:

```json
{
  "ok": true,
  "fecha_corte": "2026-12-31",
  "activo": {
    "data": [
      {"cuenta_id": 1, "codigo": "1.1.1.01", "nombre": "Caja", "saldo": "165.00"}
    ],
    "total": "165.00"
  },
  "pasivo": {"data": [], "total": "0.00"},
  "patrimonio": {"data": [], "total": "100.00"},
  "resultado_ejercicio": "65.00",
  "total_pasivo_mas_patrimonio_y_resultado": "165.00",
  "balance_verificacion": true,
  "mensaje": ""
}
```

### Estado de resultados

```http
GET /reportes/api/estado-resultados/?fecha_desde=YYYY-MM-DD&fecha_hasta=YYYY-MM-DD
```

Las fechas son opcionales; si se omiten, se usa el mes actual. El periodo es inclusivo. Se
devuelven las cuentas con movimientos confirmados del periodo agrupadas como ingresos y gastos,
su total, la utilidad antes de impuestos, el IUE estimado y la utilidad neta. El IUE se calcula
como el 25 % de la utilidad antes de impuestos cuando esta es positiva; para una pérdida, es cero.

Respuesta de ejemplo:

```json
{
  "ok": true,
  "periodo": {
    "fecha_desde": "2026-12-01",
    "fecha_hasta": "2026-12-31"
  },
  "ingresos": {
    "data": [
      {"cuenta_id": 2, "codigo": "5.1.1.01", "nombre": "Ventas", "monto": "60.00"}
    ],
    "total": "60.00"
  },
  "gastos": {"data": [], "total": "0.00"},
  "utilidad_antes_impuestos": "60.00",
  "iue": "15.00",
  "utilidad_neta": "45.00",
  "mensaje": ""
}
```

## Validaciones y acceso

- Los endpoints aceptan únicamente `GET` y requieren autenticación.
- Los roles `admin`, `contador` y `consulta` tienen permiso de lectura.
- Las fechas deben usar el formato `YYYY-MM-DD`; una fecha inválida o un periodo invertido
  devuelve HTTP `400` con `ok: false` y errores JSON.
- Solo se consideran comprobantes confirmados. Los borradores y anulados no afectan los reportes.
- No se requieren migraciones.

## Ejecución y pruebas

Desde el directorio `zentra/`, configura la base de datos como se explica en el
[`README.md`](../../README.md), aplica migraciones y levanta Django:

```bash
python manage.py migrate
python manage.py runserver 127.0.0.1:8000
```

Con una sesión autenticada, consulta los endpoints en el navegador o mediante un cliente HTTP que
envíe la cookie de sesión:

```text
http://127.0.0.1:8000/reportes/api/balance-general/?fecha=2026-12-31
http://127.0.0.1:8000/reportes/api/estado-resultados/?fecha_desde=2026-12-01&fecha_hasta=2026-12-31
```

Ejecuta las pruebas del módulo con:

```bash
python manage.py test reportes.tests
```
