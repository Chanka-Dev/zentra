# F-08 — Carga del caso contable J-05

El comando `cargar_datos_contables_prueba` carga el caso ficticio J-05 de Comercial La Canasta,
incluido en `docs/qa/J-05-caso-contable-prueba.xlsx`:

- 25 comprobantes cuadrados, identificados por referencia `J05-001` a `J05-025`.
- Fechas del 8 al 14 de diciembre de 2026.
- Las 16 cuentas de detalle usadas en los asientos, tomadas del plan de cuentas precargado.
- Un cliente y un proveedor ficticios, asociados a los comprobantes de cuentas por cobrar y pagar.
- Totales Debe y Haber de Bs 287.520 cada uno, conforme a la hoja de control del caso.

El orden de carga sigue el patrón de superorganico: preparar el plan de cuentas y los terceros,
crear los comprobantes con detalles asociados a cuentas y confirmar cada asiento mediante el
servicio contable. Zentra reutiliza las cuentas de su migración de seed; el caso J-05 es una serie
de asientos ya definida, por lo que no crea ventas, compras ni productos ficticios aparte.

Los modelos mínimos de cliente/proveedor siguen los campos de identificación y contacto usados en
superorganico. Como el Excel J-05 no entrega NIT ni datos de contacto, se dejan vacíos en vez de
inventar información. El comando es idempotente: si una referencia `J05-xxx` ya existe, la omite
sin modificarla ni duplicarla. La carga se ejecuta en una transacción; si falta o no está
disponible alguna cuenta, se revierte. No se aplican impuestos ni otros tratamientos fiscales,
respetando los supuestos del Excel.

El usuario asociado a los comprobantes es `datos_prueba_f08`. Se crea inactivo y con contraseña
no utilizable; solo identifica quién creó los registros y no permite iniciar sesión.

## Ejecución

Ejecuta estos comandos desde el directorio `zentra/`, con PostgreSQL configurado en `.env` y
**solo contra una base de desarrollo o pruebas**:

```bash
python manage.py migrate
python manage.py cargar_datos_contables_prueba
```

El comando usa las fechas fijas del caso J-05, no la fecha actual. Si se ejecuta nuevamente,
omitirá las referencias que ya estén cargadas.

Para ver la ayuda del comando:

```bash
python manage.py help cargar_datos_contables_prueba
```

## Pruebas

```bash
python manage.py test comprobantes.test_management_commands
```
