from datetime import date, datetime, timezone
from app.core.database import Base
from app.core.constants import SUPPORTED_LANGUAGES
from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Column,
    Date,
    DateTime,
    SmallInteger,
    String,
    Text,
)
import uuid



class ReadingModel(Base):
    """
    Modelo de SQLAlchemy (ORM) para la tabla 'readings' (lecturas).
    
    Este modelo es compatible con SQLAlchemy 2.1.9 y con el esquema pensado para sincronización entre SQLite (local) y PostgreSQL (cloud).
    Como el esquema contempla tanto SQLite como PostgreSQL —y en SQLite el campo sync_status es específico del lado local—, se incluye sync_status en el modelo base y se marca con un comentario dónde conviene omitirlo o ajustarlo si el modelo se reutiliza exclusivamente en el servidor PostgreSQL.
    """

    __tablename__ = "readings"

    __table_args__ = (
        CheckConstraint("format IN (1, 2)", name="ck_readings_format"),
        CheckConstraint(
            f"language IN ({', '.join([repr(lang) for lang in SUPPORTED_LANGUAGES])})",
            name="ck_readings_language",
        ),
        CheckConstraint(
            "reading_status IN ('in_progress', 'completed', 'abandoned', 'paused')",
            name="ck_readings_reading_status",
        ),
        CheckConstraint(
            "sync_status IN ('synced', 'pending')",
            name="ck_readings_sync_status",
        ),
    )

    # Identificador propio en BD (UUID en formato texto para portabilidad SQLite/PostgreSQL)
    id = Column(
        "id",
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )

    title = Column(
        "title",
        String(255),
        nullable=False,
    )

    author = Column(
        "author",
        String(255),
        nullable=False,
    )

    # 1 = físico, 2 = digital
    format = Column(
        "format",
        SmallInteger,
        nullable=False,
    )

    # Códigos ISO de idiomas
    language = Column(
        "language",
        String(2),
        nullable=False,
    )

    # Fecha calendario pura (YYYY-MM-DD) sin zona horaria
    started_on = Column(
        "started_on",
        Date,
        nullable=False,
    )

    # Fecha calendario pura (YYYY-MM-DD) o NULL si está abierta
    finished_on = Column(
        "finished_on",
        Date,
        nullable=True,
    )

    reading_status = Column(
        "reading_status",
        String(20),
        nullable=False,
        default="in_progress",
        server_default="in_progress",
    )

    # Marca de tiempo UTC (TIMESTAMPTZ en PostgreSQL; texto/ISO en SQLite según dialecto)
    created_at = Column(
        "created_at",
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )

    # Marca de tiempo UTC usada para Last-Write-Wins
    updated_at = Column(
        "updated_at",
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    # Control de sincronización manual (principalmente para SQLite local)
    sync_status = Column(
        "sync_status",
        String(16),
        nullable=False,
        default="pending",
        server_default="pending",
    )

    # Borrado lógico (soft delete)
    is_deleted = Column(
        "is_deleted",
        Boolean,
        nullable=False,
        default=False,
        server_default="false",
    )
