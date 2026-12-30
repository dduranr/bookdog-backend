# BookDog Backend API

Backend oficial en Python (FastAPI + SQLAlchemy + Pydantic v2) para **BookDog**, una aplicación móvil personal orientada a la gestión y análisis de hábitos de lectura bajo un paradigma **Local-First** y sincronización remota con PostgreSQL.

## Stack Tecnológico y Arquitectura
* **Framework Web:** FastAPI (Python 3.11+)
* **ORM:** SQLAlchemy (con control explícito de sesiones y transacciones)
* **Validación de Datos:** Pydantic v2
* **Base de Datos:** PostgreSQL 18 (ejecutándose en contenedor Docker / Colima)
* **Migraciones:** Alembic

## Arquitectura y Versionado de la API
* **Prefijo de versión:** Los endpoints de la API están versionados mediante prefijos dinámicos (por defecto `/api/v1/...`), configurados centralmente en `app/core/config.py` a través de `API_V1_STR`. Esto permite futuras evoluciones (v2, v3) de forma transparente sin alterar la lógica de negocio ni requerir cambios complejos en el código.

## Estructura del Proyecto
* `app/`: Código fuente principal de la aplicación FastAPI.
  * `api/`: Routers y endpoints REST (`v1/` con endpoints de lectura, salud, sincronización por lotes, etc.).
  * `core/`: Configuración, conexión, constantes y gestión global de la base de datos (`config.py`, `database.py`, `constants.py`).
  * `models/`: Modelos ORM de SQLAlchemy (`reading.py`).
  * `schemas/`: Esquemas Pydantic para validación estricta, tipos (`Literal` multiidioma con soporte para 14 códigos ISO: `en`, `es`, `zh`, `hi`, `ar`, `fr`, `bn`, `pt`, `id`, `ur`, `de`, `ru`, `ja`, `it`) y serialización de datos de entrada/salida (`reading.py`).
  * `crud/`: Capa de acceso a datos y operaciones de negocio (`reading.py`).
  * `main.py`: Punto de entrada principal de la aplicación FastAPI.
* `scripts/`: Herramientas auxiliares y scripts de carga idempotente (`load_readings.py` y el archivo histórico legacy `readings-history.json`).
* `tests/`: Pruebas unitarias e integración con `pytest` (`test_reading.py`).
* `alembic/`: Control de versiones y migraciones de base de datos (`env.py`, `versions/`).
* `requirements.txt`: Dependencias del proyecto Python.
* `.env.example`: Plantilla de variables de entorno para configuración local o cloud.

## Selección Dinámica de Base de Datos (Local vs. Cloud / Neon.com u otro proveedor)
El sistema soporta un mecanismo de selección híbrida y dinámica para alternar entre una base de datos PostgreSQL local (desarrollo/pruebas) y una base de datos en la nube (como **Neon.com** o cualquier otro proveedor compatible con PostgreSQL) mediante la variable de entorno `USE_CLOUD_DB`:

- **Modo Local (`USE_CLOUD_DB=false`)**: La aplicación utiliza la URL definida en `DATABASE_URL` apuntando al contenedor local de PostgreSQL.
- **Modo Cloud / Nube (`USE_CLOUD_DB=true`)**: La aplicación evalúa la variable `CLOUD_DATABASE_URL_POOLED` (o `CLOUD_DATABASE_URL`) apuntando al proveedor en la nube (por ejemplo, Neon.com, AWS RDS, Supabase, etc.), habitualmente con soporte cifrado SSL obligatorio (`?sslmode=require`).

Variables esperadas en el archivo `.env`:
```env
USE_CLOUD_DB=false
DATABASE_URL=postgresql+psycopg://db_user:db_pass@127.0.0.1:5432/db_name
CLOUD_DATABASE_URL_POOLED=postgresql://... (Connection string del proveedor en la nube con ?sslmode=require)
```


## Guía de Configuración y Arranque

1. **Configurar el archivo de entorno (`.env`):**
   Copia el archivo de plantilla `.env.example` y renómbralo a `.env`, reemplazando los valores predeterminados con tus propias credenciales (locales o de cualquier proveedor de PostgreSQL como Neon.com):
   ```bash
   cp .env.example .env
   ```

2. **Clonar e iniciar el entorno virtual:**
   ```bash
   python3.11 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

3. **Iniciar PostgreSQL (en este ejemplo se hace vía Colima / Docker):**
   ```bash
   colima start --cpu 4 --memory 4
   docker ps
   ```

4. **Aplicar Migraciones de Base de Datos (Alembic):**
   ```bash
   alembic upgrade head
   ```

5. **Ejecutar Carga Idempotente de Datos Históricos:**
   ```bash
   PYTHONPATH=. python3 scripts/load_readings.py
   ```

6. **Arrancar la Aplicación en Modo Desarrollo:**
   ```bash
   fastapi dev app/main.py
   ```
   *(O usando Uvicorn directamente: `uvicorn app.main:app --reload`)*

## Ejecución de Pruebas Unitarias
Las pruebas están diseñadas para ejecutarse contra la base de datos PostgreSQL real configurada en el entorno:
```bash
source venv/bin/activate
PYTHONPATH=. pytest -v
```
