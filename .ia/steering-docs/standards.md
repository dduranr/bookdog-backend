# Estándares de Código Python + FastAPI + SQLAlchemy (standards.md)

## Objetivo
Definir las normas de desarrollo para asegurar la consistencia, calidad y mantenibilidad del sistema.

## Documentación y Referencias
* [FastAPI Documentation](https://fastapi.tiangolo.com/)
* [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
* [Pydantic Documentation](https://docs.pydantic.dev/)

## Estándares de Codificación
* **Estilo de Código:** Seguir estrictamente [PEP 8](https://peps.python.org/pep-0008/).
* **Convenciones de Nombres:**
    * **snake_case:** Obligatorio para funciones, variables, métodos y nombres de módulos (ej. `get_user_by_id`, `db_session`).
    * **PascalCase:** Obligatorio para clases, modelos de SQLAlchemy y modelos Pydantic (ej. `User`, `UserCreate`, `UserResponse`).
* **Idioma:**
    * **Código:** Nombres de variables, funciones, clases, endpoints y campos de base de datos deben estar en inglés.
    * **Comentarios y Docstrings:** Deben redactarse preferiblemente en español o inglés de forma consistente.
* **Docstrings:**
    * Obligatorios en cada nueva función, método o clase.
    * Seguir el estándar [PEP 257](https://www.python.org/dev/peps/pep-0257/).
    * Incluir descripción del propósito, parámetros (`Args`) y retorno (`Returns`).

## Buenas Prácticas en FastAPI & SQLAlchemy
* Separación clara entre Modelos SQLAlchemy (`models/`), Esquemas Pydantic (`schemas/`) y Lógica CRUD (`crud/`).
* Manejo adecuado de excepciones HTTP (`HTTPException`) y códigos de estado correctos (`200 OK`, `201 Created`, `404 Not Found`, etc.).
* Tipado estricto con Python `typing` en todas las funciones y endpoints.
