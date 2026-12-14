# Flujos de Trabajo (workflows.md)

## Objetivo
Instrucciones operativas para la gestión del entorno de desarrollo, ejecución de pruebas y despliegue.

## Estructura de Gobernanza
* **Nota importante:** Todos los archivos de reglas y gobernanza ubicados en `.clinerules/` son enlaces simbólicos que apuntan directamente a los archivos fuente correspondientes dentro de la carpeta `.ia/steering-docs/`. Por lo tanto, cualquier modificación en la gobernanza debe realizarse exclusivamente en los archivos fuente ubicados en `.ia/steering-docs/`.

## Arranque del Entorno de Desarrollo
1. Activar obligatoriamente el entorno virtual antes de ejecutar comandos de la aplicación o pruebas:
   ```bash
   source venv/bin/activate
   ```
2. Ejecutar la aplicación en modo desarrollo:
   ```bash
   fastapi dev app/main.py
   ```
   *(Alternativamente, se puede utilizar Uvicorn: `uvicorn app.main:app --reload`)*

## Ejecución de Pruebas
* **Herramientas utilizadas:** `pytest` como framework de pruebas y `TestClient` (de FastAPI) para realizar solicitudes HTTP simuladas a los endpoints de la API.
* **Procedimiento y Comandos:**
  1. Activar el entorno virtual:
     ```bash
     source venv/bin/activate
     ```
  2. Ejecutar las pruebas asegurando que el directorio raíz esté en el PYTHONPATH para la correcta resolución de los módulos (`app`):
     ```bash
     PYTHONPATH=. pytest
     ```
* **Casos de prueba implementados (`tests/test_customer.py`):**
  - `test_create_customer`: Verifica la creación exitosa de un cliente a través del endpoint `POST /customers`, validando el código de respuesta HTTP `201 Created`, la serialización correcta del esquema y que el estado por defecto sea `PENDING`.
  - `test_create_customer_duplicate_email`: Verifica que al intentar registrar un cliente con un correo electrónico duplicado, la API retorne correctamente un código HTTP `400 Bad Request` controlado mediante `HTTPException`.

## Gestión de Migraciones (Alembic)
* Crear una nueva migración:
   ```bash
   alembic revision --autogenerate -m "descripción de la migración"
   ```
* Aplicar migraciones:
   ```bash
   alembic upgrade head
   ```


