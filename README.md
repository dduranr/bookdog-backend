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

## Seguridad y Autenticación por Pre-Shared Key (Bearer Token)
Para evitar los costos operativos y la complejidad de un sistema completo de autenticación de usuarios (registro, gestión de contraseñas, tokens JWT con expiración, etc.) manteniendo una arquitectura **Local-First** donde los datos de los usuarios se almacenan exclusivamente en SQLite local en sus dispositivos y **únicamente el propietario** puede realizar respaldos en la nube (Neon.com), toda la API está protegida mediante una **Clave Precompartida (*Pre-Shared Key* / *Bearer Token*)**.

### Funcionamiento
* Todos los endpoints de la API (incluyendo lectura, escritura, sincronización y health checks) requieren obligatoriamente la inclusión de una cabecera HTTP `Authorization` con el prefijo `Bearer`.
* El servidor valida este token comparándolo de forma segura (prevenientes ataques de temporización con `secrets.compare_digest`) contra la variable de entorno `API_SECRET_KEY`.
* La aplicación móvil de React Native almacena este secreto de forma segura en `expo-secure-store` tras configurarlo en el dispositivo personal, impidiendo que clientes generales no autorizados consuman recursos de tu base de datos en Neon.

### Generación de un Secret Key Seguro
Para producción o entornos seguros, puedes generar un token aleatorio, robusto y criptográficamente seguro ejecutando el siguiente comando en tu terminal:

```bash
openssl rand -hex 32
```
Este comando generará una cadena hexadecimal larga (ej. `f4c8b2a1e9...`), la cual deberás configurar en tu archivo `.env` del servidor y registrar en tu dispositivo móvil:

```env
API_SECRET_KEY=tu_token_generado_con_openssl_rand_hex_32
```

### Cómo Consumir los Endpoints Protegidos
Para realizar peticiones HTTP a cualquier endpoint de la API, es necesario enviar la cabecera `Authorization: Bearer <API_SECRET_KEY>`.

#### 1. Obtener la lista de lecturas (`GET /api/v1/readings`)
```bash
curl -X 'GET' \
  'http://localhost:8000/api/v1/readings' \
  -H 'accept: application/json' \
  -H 'Authorization: Bearer tu_token_generado_con_openssl_rand_hex_32'
```

#### 2. Sincronización unidireccional por lotes desde local (SQLite) a cloud (PostgreSQL) (`POST /api/v1/readings/sync`)
```bash
curl -X 'POST' \
  'http://localhost:8000/api/v1/readings/sync' \
  -H 'accept: application/json' \
  -H 'Authorization: Bearer tu_token_generado_con_openssl_rand_hex_32' \
  -H 'Content-Type: application/json' \
  -d '{
    "items": []
  }'
```

#### 3. Verificación de salud del sistema (`GET /api/v1/health`)
```bash
curl -X 'GET' \
  'http://localhost:8000/api/v1/health' \
  -H 'accept: application/json' \
  -H 'Authorization: Bearer tu_token_generado_con_openssl_rand_hex_32'
```

> **Nota interactiva:** Si ejecutas la aplicación en modo desarrollo, puedes acceder a la documentación interactiva en `http://localhost:8000/docs`, hacer clic en el botón **Authorize** e introducir tu `API_SECRET_KEY` para probar todos los endpoints directamente desde Swagger.
