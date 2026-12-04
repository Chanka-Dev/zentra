## Qué cambia

<!-- Resume de forma clara qué implementa o corrige este PR -->

## Issue relacionado

Closes #

## Cómo probarlo

1. Actualizar con `main` y activar `.venv`.
2. Ejecutar migraciones si aplica (`python manage.py migrate`).
3. Pasos de prueba en el navegador o con `python manage.py test`:

## Capturas de pantalla

<!-- Adjuntar capturas si el cambio modifica la interfaz -->

## Lista de verificación

- [ ] Probado en local sin errores en consola ni servidor.
- [ ] `ruff check .` pasa sin errores.
- [ ] Todas las migraciones necesarias están incluidas (y no modifican migraciones ya integradas en `main`).
- [ ] No se incluyeron secretos ni archivos ignorados (`.env`, `.venv/`, `__pycache__/`).
- [ ] La rama está actualizada con `main` y sin conflictos.
- [ ] Puedo explicar el código escrito en la defensa individual.
