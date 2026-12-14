# Arquitectura del Entorno (architecture.md)

## Objetivo
Este documento define la estructura y componentes del proyecto basado en Python, FastAPI y SQLAlchemy.

## Runtime y Tecnologías
* **Python:** 3.11+ (Instalado mediante Homebrew como `python3.11`, a diferencia de la versión por defecto del sistema macOS que es 3.9.6. El entorno virtual debe crearse y ejecutarse explícitamente con `python3.11 -m venv venv`).
* **Framework Web:** FastAPI
* **ORM:** SQLAlchemy (con soporte async/sync)
* **Validación de Datos:** Pydantic v2
* **Base de Datos:** PostgreSQL

## Estructura del Proyecto
* `app/`: Directorio principal de la aplicación FastAPI.
  * `api/`: Routers y endpoints de la API (v1, etc.).
  * `core/`: Configuración, seguridad, dependencias y base de datos (`database.py`, `config.py`).
  * `models/`: Modelos de SQLAlchemy (ORM).
  * `schemas/`: Esquemas de Pydantic para validación y serialización de datos.
  * `crud/`: Funciones de acceso a datos y operaciones CRUD.
* `tests/`: Pruebas unitarias y de integración (pytest).

