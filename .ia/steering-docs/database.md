# Gestión de Base de Datos (database.md)

## Objetivo
Configuración y reglas de buenas prácticas para la interacción con la base de datos mediante SQLAlchemy y migraciones con Alembic.

## Estructura de Gobernanza
* **Nota importante:** Todos los archivos de reglas y gobernanza ubicados en `.clinerules/` son enlaces simbólicos que apuntan directamente a los archivos fuente correspondientes dentro de la carpeta `.ia/steering-docs/`. Por lo tanto, cualquier modificación en la gobernanza debe realizarse exclusivamente en los archivos fuente ubicados en `.ia/steering-docs/`.

## Entorno y Contenedor PostgreSQL
* **Runtime:** macOS con Colima
* **Comando de arranque:** 
  ```bash
  colima start --cpu 4 --memory 4
  ```
* **Contenedor PostgreSQL:** 
  * Nombre del contenedor: `shared_postgres_18`
  * Imagen: `postgres:18`
  * Puerto: `5432` (`0.0.0.0:5432->5432/tcp`)
* **Verificación del servicio:**
  ```bash
  docker ps
  ```

## Conexión y Sesiones
* Utilizar `SessionLocal` o dependencias de FastAPI (`Depends(get_db)`) para la inyección de sesiones de SQLAlchemy de manera segura y garantizando el cierre correcto de la conexión.
* Gestionar transacciones explícitamente (`db.commit()`, `db.rollback()`, `db.refresh()`).

## Reglas de Interacción
* **Integridad:** Respetar las restricciones de claves foráneas, índices y tipos de datos definidos en los modelos SQLAlchemy.
* **Seguridad:** Evitar consultas SQL crudas (`text()`) a menos que sea estrictamente necesario y seguro contra inyecciones SQL.
* **Migraciones:** Utilizar Alembic para cualquier cambio en el esquema de la base de datos. No modificar la BD directamente sin versionar la migración.


