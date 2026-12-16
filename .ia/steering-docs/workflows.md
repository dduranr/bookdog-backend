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
* **Casos de prueba implementados (`tests/test_reading.py`):**
  - `test_health_check`: Comprueba el estado de salud del sistema y la conectividad contra la base de datos PostgreSQL mediante el endpoint `/health`.
  - `test_create_reading`: Verifica la creación exitosa de una lectura a través de `POST /readings`, validando el código de respuesta HTTP `201 Created`, la serialización correcta del esquema y que el estado por defecto sea `pending`.
  - `test_get_readings_list`: Comprueba la recuperación de todas las lecturas y el filtrado opcional por título y autor.
  - `test_get_reading_by_id_and_update`: Valida la consulta de una lectura específica por su UUID y su actualización parcial mediante `PATCH /readings/{id}/status`.
  - `test_sync_readings_batch`: Comprueba el proceso de sincronización por lotes (`Last-Write-Wins`) a través de `POST /readings/sync/batch`.

## Gestión de Migraciones (Alembic)
* Crear una nueva migración:
   ```bash
   alembic revision --autogenerate -m "descripción de la migración"
   ```
* Aplicar migraciones:
   ```bash
   alembic upgrade head
   ```


