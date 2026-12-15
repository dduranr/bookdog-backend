from typing import List, Optional
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models.reading import ReadingModel
from app.schemas.reading import ReadingCreateSchema, ReadingUpdateSchema, ReadingStatusUpdateSchema

# ==============================================================================
# Lógica de Acceso a Datos y Operaciones CRUD (app/crud/reading.py)
# ==============================================================================
# Este módulo contiene las funciones encargadas de interactuar directamente con 
# la base de datos utilizando SQLAlchemy, aplicando el patrón MVC.
# ==============================================================================


def get_readings(db: Session, title: Optional[str] = None, author: Optional[str] = None) -> List[ReadingModel]:
    """
    Recupera una lista de todas las lecturas registradas en base de datos, 
    con la opción de filtrar opcionalmente por title y author.
    """
    query = db.query(ReadingModel)
    if title is not None:
        query = query.filter(ReadingModel.title == title)
    if author is not None:
        query = query.filter(ReadingModel.author == author)
    return query.all()


def get_reading_by_id(db: Session, reading_id: str) -> Optional[ReadingModel]:
    """
    Recupera una lectura específica por su ID.
    El Optional permite devolver el registro encontrado como instancia de ReadingModel o como None si no encuentra nada.
    """
    return db.query(ReadingModel).filter(ReadingModel.id == reading_id).first()


def create_reading(db: Session, schema: ReadingCreateSchema) -> ReadingModel:
    """Crea y almacena una nueva lectura en la base de datos."""
    db_reading = ReadingModel(
        title=schema.title,
        author=schema.author,
        format=schema.format,
        language=schema.language,
        started_on=schema.started_on,
        finished_on=schema.finished_on,
        reading_status=schema.reading_status,
        created_at=schema.created_at or func.now(),
        updated_at=schema.updated_at or func.now(),
        sync_status=schema.sync_status,
    )
    try:
        db.add(db_reading)
        db.commit()
        db.refresh(db_reading)
        return db_reading
    except IntegrityError:
        db.rollback()
        raise


def update_reading(db: Session, db_reading: ReadingModel, schema: ReadingUpdateSchema) -> ReadingModel:
    """
        Actualiza parcialmente un registro de lectura existente en la base de datos.

        Extrae únicamente los campos validados por `schema`,
        los asigna sobre la instancia ORM `db_reading`, confirma la transacción y
        refresca el objeto con el estado persistido. Si ocurre una violación de
        restricción de integridad, revierte la transacción y propaga el error.

        Args:
            db (Session): Sesión activa de SQLAlchemy usada para persistir y refrescar
                los cambios.
            db_reading (ReadingModel): Registro de la BD que se desea actualizar,
                dicho registro viene como una instancia de ReadingModel.
            schema (ReadingUpdate): Esquema Pydantic con los datos de
                actualización parcial.

        Returns:
            ReadingModel: La misma instancia `db_reading` ya confirmada en la base
                de datos y refrescada con los valores actuales.

        Raises:
            IntegrityError: Si la actualización viola una restricción de base de
                datos (como `CHECK`, `NOT NULL` o unicidad). Antes de relanzar la
                excepción se ejecuta `db.rollback()`.
    """
    update_data = schema.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_reading, key, value)

    try:
        db.commit()
        db.refresh(db_reading)
        return db_reading
    except IntegrityError:
        db.rollback()
        raise


def update_reading_status(db: Session, db_reading: ReadingModel, schema: ReadingStatusUpdateSchema) -> ReadingModel:
    """Actualiza el estado de lectura (y opcionalmente finished_on y updated_at) de una lectura."""
    db_reading.reading_status = schema.reading_status
    if schema.finished_on is not None:
        db_reading.finished_on = schema.finished_on
    if schema.updated_at is not None:
        db_reading.updated_at = schema.updated_at

    try:
        db.commit()
        db.refresh(db_reading)
        return db_reading
    except IntegrityError:
        db.rollback()
        raise


def delete_reading(db: Session, db_reading: ReadingModel, soft: bool = True) -> ReadingModel:
    """Elimina una lectura de la base de datos (por defecto borrado lógico / soft delete)."""
    if soft:
        db_reading.is_deleted = True
        db.commit()
        db.refresh(db_reading)
        return db_reading
    else:
        db.delete(db_reading)
        db.commit()
        return db_reading
