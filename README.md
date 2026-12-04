# Zentra — Sistema Web de Gestión Contable

Proyecto integrador para la materia **Diseño Web II** (Ingeniería de Sistemas — UPDS).  
**Docente:** Ing. Cristhian Fabian Saiquita Banda  
**Periodo:** 3 al 22 de diciembre de 2026 (23 de diciembre como colchón)

Sistema web de gestión contable basado en las funcionalidades de MONICA 8.5, estructurado en 6 módulos:
1. **Inicio y administración (`core`)**: login/logout, dashboard, información de la empresa, usuarios básicos y menú.
2. **Plan de cuentas (`cuentas`)**: código, nombre, descripción, tipo (Activo, Pasivo, Patrimonio, Ingresos, Gastos), búsqueda, edición y desactivación.
3. **Comprobantes contables (`comprobantes`)**: número, fecha, concepto, cuentas, importes Debe y Haber, edición, confirmación (validando `Debe == Haber`) y anulación controlada.
4. **Libros contables (`libros`)**: libro diario (filtro por periodo) y libro mayor (movimientos y saldo por cuenta, filtros por fecha y cuenta).
5. **Cuentas por cobrar y pagar (`cartera`)**: clientes, proveedores, cuentas por cobrar/pagar, emisión y vencimiento, importes pendientes, registro de cobros/pagos y estados de pago.
6. **Reportes (`reportes`)**: balance general, estado de resultados, resumen de ingresos y gastos, reporte de comprobantes y movimientos por cuenta (siempre calculados desde operaciones registradas).

---

## Stack Acordado

- **Backend:** Python 3.12 / 3.13, Django 5.2 LTS (plantillas Django, ORM, autenticación).
- **Base de datos:** PostgreSQL *(por confirmar con el docente — ver P-06)*.
- **Frontend:** HTML5, CSS3, Bootstrap 5.3, JavaScript (DOM), jQuery 3.7, DataTables (versión única para todo el equipo), Chart.js 4.
- **Comunicación:** AJAX con jQuery y respuestas JSON (`JsonResponse`).

---

## Integrantes y Roles

| Integrante | Rol / Cargo | Foco principal |
|---|---|---|
| **Pedro** | Líder de proyecto y Scrum Master | Repositorio, coordinación, integración, revisión de PR, soporte, login y comprobantes |
| **Cecilia** | Diseño gráfico y estilos | Logotipo, guía de estilos, CSS base, estética general del sistema |
| **Fabricio** | Backend y representante de entrevista | Entrevista al cliente, diagrama BD, plan de cuentas, libros y reportes |
| **Andy** | Frontend | Plantilla base (`base.html`), DataTables reutilizable, helper AJAX/jQuery/Chart.js |
| **Jhoel** | Documentación | Requerimientos, actas de sprint, manual de usuario, presentación y caso contable de prueba |
| **Cristian** | Prototipado UX/UI y control de calidad | Mockups navegables, clientes/proveedores y cartera, pruebas funcionales |

---

## Instalación Local

> Cuando se integre el proyecto Django base (`P-08`), seguir estos pasos:

1. **Clonar el repositorio:**
   ```bash
   git clone https://github.com/Chanka-Dev/zentra.git
   cd zentra
   ```
2. **Crear y activar entorno virtual:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # En Windows: venv\Scripts\activate
   ```
3. **Instalar dependencias:**
   ```bash
   pip install -r requirements.txt
   ```
4. **Configurar variables de entorno:**
   ```bash
   cp .env.example .env
   # Editar .env con credenciales de base de datos y SECRET_KEY local
   ```
5. **Ejecutar migraciones y servidor local:**
   ```bash
   python manage.py migrate
   python manage.py runserver
   ```

---

## Reglas del Equipo y Flujo Git

1. **Nadie hace push directo a `main`.** Trabajar siempre desde una rama por issue:
   - `feature/<nro>-descripcion` (ej. `feature/12-plan-cuentas`)
   - `fix/<nro>-descripcion` (ej. `fix/18-total-debe`)
   - `docs/<nro>-descripcion` (ej. `docs/20-manual`)
2. **Todo cambio entra por Pull Request** enlazado al issue (`Closes #<nro>`), con **1 aprobación** de Pedro y conversaciones resueltas. Solo merge **Squash**.
3. Antes de pedir revisión: actualizar la rama con `main` (`git pull origin main`), resolver conflictos y probar localmente.
4. Prefijos de commit obligatorios: `feat:`, `fix:`, `docs:`, `refactor:`, `test:`.
5. **Nunca subir** `.env`, contraseñas, `venv/` ni `__pycache__/`.
6. Subir todas las migraciones al repo; **no editar migraciones ya integradas en `main`**; avisar al equipo antes de modificar modelos compartidos.
7. Reglas contables obligatorias:
   - Importes siempre con `DecimalField`.
   - Guardado de comprobantes dentro de `transaction.atomic()`.
   - Validación `Debe == Haber` en el servidor (en JS solo como ayuda visual).
   - Los comprobantes **se anulan, nunca se borran**.
8. El HTML base se renderiza desde Django; JS/jQuery solo para interacción DOM, AJAX y tablas usando el componente común de DataTables.
9. Todo trabajo debe tener un issue asignado y criterio de terminado. Si un bloqueo supera medio día, avisar en el issue.
10. Revisión diaria de PR cada noche.

---

## Puntos por Confirmar con el Docente (P-06)

- [ ] Confirmar motor de base de datos: PostgreSQL vs. MySQL.
- [ ] Confirmar obligatoriedad de jQuery.
- [ ] Confirmar formato de entrega de los 8 entregables.
- [ ] Confirmar fecha y modalidad exacta de la defensa individual.
