# F-06 — Backend JSON del Libro diario

Consulta únicamente comprobantes confirmados dentro del rango de fechas solicitado y devuelve
cada comprobante con sus líneas contables, además de los totales Debe/Haber del periodo.

## Endpoint

```http
GET /libros/api/diario/?fecha_desde=YYYY-MM-DD&fecha_hasta=YYYY-MM-DD
```

Los parámetros son opcionales. Si se omiten, se consulta el mes actual en la zona horaria
configurada en Django (`America/La_Paz`). La fecha inicial y final son inclusivas. Si una fecha
tiene formato inválido o `fecha_desde` es posterior a `fecha_hasta`, el endpoint responde `400`
con los errores en JSON.

Requiere sesión autenticada. Los roles `admin`, `contador` y `consulta` pueden consultar el libro.
El endpoint es de solo lectura.

### Ejemplo de respuesta

```json
{
  "ok": true,
  "periodo": {
    "fecha_desde": "2026-12-01",
    "fecha_hasta": "2026-12-31"
  },
  "data": [
    {
      "id": 1,
      "numero": "ING-2026-00001",
      "fecha": "2026-12-10",
      "tipo": "ingreso",
      "concepto": "Cobro de servicios",
      "referencia": "",
      "total_debe": "125.50",
      "total_haber": "125.50",
      "lineas": [
        {
          "id": 1,
          "orden": 1,
          "cuenta_id": 1,
          "cuenta_codigo": "1.1.01",
          "cuenta_nombre": "Caja",
          "descripcion": "Ingreso a caja",
          "debe": "125.50",
          "haber": "0.00"
        }
      ]
    }
  ],
  "totales": {
    "comprobantes": 1,
    "total_debe": "125.50",
    "total_haber": "125.50"
  },
  "mensaje": ""
}
```

## Ejecución local

Desde el directorio `zentra/`, configura las variables de conexión a PostgreSQL según
`.env.example`, instala las dependencias y ejecuta:

```bash
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Con una sesión iniciada, consulta el periodo en el navegador o mediante un cliente HTTP que envíe
la cookie de sesión y el token CSRF cuando corresponda:

```text
http://127.0.0.1:8000/libros/api/diario/?fecha_desde=2026-12-01&fecha_hasta=2026-12-31
```

Para ejecutar las pruebas específicas del endpoint:

```bash
python manage.py test libros.tests
```
