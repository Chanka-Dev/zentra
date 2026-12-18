# API de Reportes de Comprobantes, Movimientos y Resumen (`P-13`)

Endpoints JSON adicionales en `reportes` para el módulo 6 (`A-08`), protegidos con `@rol_requerido("admin", "contador", "consulta")`.

## 1. Reporte de comprobantes
- **URL:** `GET /reportes/api/comprobantes/` (nombre: `reportes:comprobantes_json`)
- **Parámetros GET opcionales:** `fecha_desde`, `fecha_hasta` (`YYYY-MM-DD`, por defecto mes en curso), `tipo` (`ingreso`, `egreso`, `traspaso`, `apertura`, `ajuste`), `estado` (`borrador`, `confirmado`, `anulado`), `q` (búsqueda en número, concepto o referencia).
- **Respuesta (`200`):** `ok`, `periodo`, `filtros`, `data` (lista de comprobantes) y `totales` (`comprobantes`, `confirmados`, `borradores`, `anulados`, `total_debe`, `total_haber`).

## 2. Movimientos por cuenta
- **URL:** `GET /reportes/api/movimientos-cuenta/` (nombre: `reportes:movimientos_cuenta_json`)
- **Parámetros GET opcionales:** `fecha_desde`, `fecha_hasta`, `cuenta_id` (opcional).
  - Con `cuenta_id` (`modo: "detalle"`): devuelve `saldo_anterior`, movimientos confirmados con saldo acumulado y `totales.saldo_final`.
  - Sin `cuenta_id` (`modo: "resumen"`): devuelve el consolidado por cada cuenta de detalle con movimientos confirmados en el periodo.

## 3. Resumen de ingresos y gastos
- **URL:** `GET /reportes/api/resumen-ingresos-gastos/` (nombre: `reportes:resumen_ingresos_gastos_json`)
- **Parámetros GET opcionales:** `fecha_desde`, `fecha_hasta`.
- **Respuesta (`200`):** `ingresos`, `gastos`, `serie_mensual` (agrupada por `YYYY-MM` para Chart.js) y `totales` (`total_ingresos`, `total_gastos`, `resultado_neto`).
