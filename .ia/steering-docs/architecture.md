# Arquitectura del Entorno (architecture.md)

## Objetivo
Este documento define la estructura y componentes del proyecto basado en Python, FastAPI y SQLAlchemy.

## Runtime y Tecnologías
* **Python:** 3.11+ (Instalado mediante Homebrew como `python3.11`, a diferencia de la versión por defecto del sistema macOS que es 3.9.6. El entorno virtual debe crearse y ejecutarse explícitamente con `python3.11 -m venv venv`).
* **Framework Web:** FastAPI
* **ORM:** SQLAlchemy (con soporte async/sync)
* **Validación de Datos:** Pydantic v2
* **Base de Datos:** PostgreSQL

## Versionado de la API (API Versioning)
Todos los endpoints principales de la aplicación exponen su ruta prefijada con la versión de la API correspondiente (por defecto `/api/v1`). Este prefijo se gestiona de forma centralizada mediante la configuración en `app/core/config.py` (`API_V1_STR`), facilitando la introducción futura de nuevas versiones (como `/api/v2`) sin modificar el código interno de los routers.

## Estructura del Proyecto
* `app/`: Directorio principal de la aplicación FastAPI.
  * `api/`: Routers y endpoints de la API (v1, etc.).
  * `core/`: Configuración, seguridad, dependencias y base de datos (`database.py`, `config.py`).
  * `models/`: Modelos de SQLAlchemy (ORM).
  * `schemas/`: Esquemas de Pydantic para validación y serialización de datos.
  * `crud/`: Funciones de acceso a datos y operaciones CRUD.
* `tests/`: Pruebas unitarias y de integración (pytest).

