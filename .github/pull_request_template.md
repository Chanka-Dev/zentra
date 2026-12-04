## Descripción del cambio

<!-- Explica brevemente qué se implementó o corrigió -->

## Issue relacionado

Closes #

## Tipo de cambio

- [ ] `feat`: Nueva funcionalidad
- [ ] `fix`: Corrección de error
- [ ] `docs`: Documentación
- [ ] `refactor`: Refactorización sin cambio funcional
- [ ] `test`: Pruebas

## Checklist obligatorio (Reglas Zentra)

- [ ] La rama está actualizada con `main` y sin conflictos.
- [ ] Se probó localmente con el entorno virtual y datos de prueba.
- [ ] No se incluyeron archivos prohibidos (`.env`, `venv/`, `__pycache__/`, credenciales).
- [ ] Si hay cambios de modelos, las migraciones están incluidas y no alteran migraciones ya integradas en `main`.
- [ ] Si toca lógica contable: se usa `DecimalField`, `transaction.atomic()` (en comprobantes), validación `Debe == Haber` en el servidor y anulación lógica sin borrado físico.
- [ ] Puedo explicar el código escrito (HTML/CSS/JS/jQuery/AJAX/Django) en la defensa individual.
