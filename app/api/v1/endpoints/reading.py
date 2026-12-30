from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.core.database import get_db
from app.schemas.reading import (
    ReadingCreateSchema,
    ReadingUpdateSchema,
    ReadingStatusUpdateSchema,
    ReadingResponseSchema,
    ReadingSyncBatchSchema,
)
from app.crud.reading import (
    get_readings,
    get_reading_by_id,
    create_reading,
    update_reading,
    update_reading_status,
    delete_reading,
)

# ==============================================================================
# Router y Endpoints de lecturas (app/api/v1/endpoints/reading.py)
# ==============================================================================

router = APIRouter(prefix="/readings", tags=["readings"])


@router.get("", response_model=List[ReadingResponseSchema], status_code=status.HTTP_200_OK)
def read_readings(
    title: Optional[str] = Query(None, description="Filtro opcional por título"),
    author: Optional[str] = Query(None, description="Filtro opcional por autor"),
    db: Session = Depends(get_db),
):
    """Lista todas las lecturas con filtro opcional por título y autor."""
    return get_readings(db=db, title=title, author=author)


@router.post("", response_model=ReadingResponseSchema, status_code=status.HTTP_201_CREATED)
def create_new_reading(payload: ReadingCreateSchema, db: Session = Depends(get_db)):
    """Crea una nueva lectura."""
    try:
        return create_reading(db=db, schema=payload)
    except IntegrityError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Error de integridad al crear la lectura.")


@router.get("/{reading_id}", response_model=ReadingResponseSchema, status_code=status.HTTP_200_OK)
def read_reading_by_id(reading_id: str, db: Session = Depends(get_db)):
    """Obtiene una lectura por su ID."""
    db_reading = get_reading_by_id(db=db, reading_id=reading_id)
    if not db_reading:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Lectura con ID '{reading_id}' no encontrada.")
    return db_reading


@router.patch("/{reading_id}", response_model=ReadingResponseSchema, status_code=status.HTTP_200_OK)
def update_existing_reading(reading_id: str, payload: ReadingUpdateSchema, db: Session = Depends(get_db)):
    """Actualiza parcialmente una lectura existente."""
    db_reading = get_reading_by_id(db=db, reading_id=reading_id)
    if not db_reading:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Lectura con ID '{reading_id}' no encontrada.")
    try:
        return update_reading(db=db, db_reading=db_reading, schema=payload)
    except IntegrityError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Error de integridad al actualizar la lectura.")


@router.patch("/{reading_id}/status", response_model=ReadingResponseSchema, status_code=status.HTTP_200_OK)
def update_reading_status_endpoint(reading_id: str, payload: ReadingStatusUpdateSchema, db: Session = Depends(get_db)):
    """Actualiza el estado de una lectura."""
    db_reading = get_reading_by_id(db=db, reading_id=reading_id)
    if not db_reading:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Lectura con ID '{reading_id}' no encontrada.")
    try:
        return update_reading_status(db=db, db_reading=db_reading, schema=payload)
    except IntegrityError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Error de integridad al actualizar el estado.")


@router.delete("/{reading_id}", response_model=ReadingResponseSchema, status_code=status.HTTP_200_OK)
def delete_existing_reading(reading_id: str, soft: bool = Query(True), db: Session = Depends(get_db)):
    """Elimina una lectura (por defecto soft delete)."""
    db_reading = get_reading_by_id(db=db, reading_id=reading_id)
    if not db_reading:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Lectura con ID '{reading_id}' no encontrada.")
    return delete_reading(db=db, db_reading=db_reading, soft=soft)


@router.post("/sync", status_code=status.HTTP_200_OK)
def sync_readings_batch(payload: ReadingSyncBatchSchema, db: Session = Depends(get_db)):
    """Sincroniza un lote de lecturas de forma unidireccional (Last-Write-Wins) desde local (SQLite) a cloud (PostgreSQL)."""
    processed = 0
    for item in payload.items:
        existing = get_reading_by_id(db=db, reading_id=item.id)
        if existing:
            if item.updated_at >= existing.updated_at:
                existing.title = item.title
                existing.author = item.author
                existing.format = item.format
                existing.language = item.language
                existing.started_on = item.started_on
                existing.finished_on = item.finished_on
                existing.reading_status = item.reading_status
                existing.updated_at = item.updated_at
                existing.sync_status = "synced"
                existing.is_deleted = item.is_deleted
        else:
            new_reading = create_reading(
                db=db,
                schema=ReadingCreateSchema(
                    title=item.title,
                    author=item.author,
                    format=item.format,
                    language=item.language,
                    started_on=item.started_on,
                    finished_on=item.finished_on,
                    reading_status=item.reading_status,
                    created_at=item.created_at,
                    updated_at=item.updated_at,
                    sync_status="synced",
                ),
            )
            new_reading.id = item.id
            new_reading.is_deleted = item.is_deleted
            db.commit()
        processed += 1

    db.commit()
    return {"message": "Sincronización por lote procesada con éxito", "processed_count": processed}

