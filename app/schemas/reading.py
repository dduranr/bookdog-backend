# ==============================================================================
# Este archivo declara los distintos esquemas Pydantic relacionados con el modelo readings.
#
# Detalles sobre el Schema y el Modelo
#   - Un Schema de Pydantic define la estructura, validación, tipos de datos y 
#       reglas de serialización para los datos que entran y salen a través de los 
#       endpoints HTTP de FastAPI (API contracts).
#   - Diferencia clave con el Modelo SQLAlchemy: Mientras que el Modelo (ORM) 
#       gestiona la persistencia y la interacción directa con las tablas de la base 
#       de datos relacional, el Schema valida los datos JSON recibidos del lectura 
#    web y formatea la respuesta devuelta por la API.
#   - ¿Qué función juega Pydantic aquí? Pydantic actúa como el motor de validación 
#       de tipos en tiempo de ejecución. Garantiza automáticamente que los datos 
#       cumplan con los tipos esperados (por ejemplo, validando formato de correo 
#       con EmailStr o longitudes con Field) y convierte objetos ORM en diccionarios 
#       JSON compatibles gracias a la configuración de conversión de atributos.
# ==============================================================================

from datetime import date, datetime, timezone
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, field_validator
from app.core.constants import SUPPORTED_LANGUAGES, LANGUAGE_DESCRIPTION

ReadingFormat = Literal[1, 2]
ReadingLanguage = Literal[*SUPPORTED_LANGUAGES]  # type: ignore[valid-type]
ReadingStatus = Literal["in_progress", "completed", "abandoned", "paused"]
SyncStatus = Literal["synced", "pending"]


def _normalize_finished_on(value: date | str | None) -> date | None:
    """Convierte '0000-00-00', cadenas vacías o None en None; valida YYYY-MM-DD."""
    if value is None:
        return None
    if isinstance(value, date) and not isinstance(value, datetime):
        return value
    if isinstance(value, str):
        cleaned = value.strip()
        if cleaned in ("", "0000-00-00", "null", "None"):
            return None
        return date.fromisoformat(cleaned)
    raise ValueError("finished_on debe ser una fecha YYYY-MM-DD válida o None")


def _normalize_utc_datetime(value: datetime | str) -> datetime:
    """Asegura que el datetime tenga zona horaria y quede normalizado a UTC."""
    if isinstance(value, str):
        # Soporta sufijo 'Z' o offsets explícitos (ej. -06:00)
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    elif isinstance(value, datetime):
        parsed = value
    else:
        raise ValueError("Se esperaba un datetime o cadena ISO-8601 válida")

    if parsed.tzinfo is None:
        raise ValueError("El timestamp debe incluir zona horaria (ej. Z o -06:00)")
    return parsed.astimezone(timezone.utc)


class ReadingBaseSchema(BaseModel):
    """Esquema Pydantic para crear o representar una lectura (datos de entrada/payload)."""

    title: str = Field(..., min_length=1, max_length=255, description="Título normalizado del libro")
    author: str = Field(..., min_length=1, max_length=255, description="Nombre normalizado del autor")
    format: ReadingFormat = Field(..., description="1 = físico, 2 = digital")
    language: ReadingLanguage = Field(..., description=LANGUAGE_DESCRIPTION)
    started_on: date = Field(..., description="Fecha calendario de inicio (YYYY-MM-DD)")
    finished_on: date | None = Field(
        default=None,
        description="Fecha calendario de término (YYYY-MM-DD) o None si está abierta",
    )
    reading_status: ReadingStatus = Field(
        default="in_progress",
        description="Estado de lectura: in_progress, completed, abandoned, paused",
    )

    @field_validator("title", "author", mode="before")
    @classmethod
    def strip_strings(cls, v: object) -> object:
        return v.strip() if isinstance(v, str) else v

    @field_validator("finished_on", mode="before")
    @classmethod
    def parse_finished_on(cls, v: object) -> object:
        return _normalize_finished_on(v)  # type: ignore[arg-type]


class ReadingCreateSchema(ReadingBaseSchema):
    """Payload para crear una lectura (desde cliente o importación JSON)."""

    sync_status: SyncStatus = Field(
        default="pending",
        description="Estado de sincronización local ('synced' o 'pending')",
    )
    created_at: datetime | None = Field(
        default=None,
        description="Marca de tiempo ISO/UTC de creación (opcional; si falta, se asigna en servidor)",
    )
    updated_at: datetime | None = Field(
        default=None,
        description="Marca de tiempo ISO/UTC de actualización para Last-Write-Wins",
    )

    @field_validator("created_at", "updated_at", mode="before")
    @classmethod
    def parse_optional_utc(cls, v: object) -> object:
        if v is None:
            return None
        return _normalize_utc_datetime(v)  # type: ignore[arg-type]


class ReadingUpdateSchema(BaseModel):
    """Payload para actualización parcial (PATCH) de campos editables."""

    title: str | None = Field(default=None, min_length=1, max_length=255)
    author: str | None = Field(default=None, min_length=1, max_length=255)
    format: ReadingFormat | None = None
    language: ReadingLanguage | None = None
    started_on: date | None = None
    finished_on: date | None = None
    reading_status: ReadingStatus | None = None
    is_deleted: bool | None = None
    updated_at: datetime | None = Field(
        default=None,
        description="Marca de tiempo ISO/UTC para resolver conflictos Last-Write-Wins",
    )

    @field_validator("title", "author", mode="before")
    @classmethod
    def strip_optional_strings(cls, v: object) -> object:
        return v.strip() if isinstance(v, str) else v

    @field_validator("finished_on", mode="before")
    @classmethod
    def parse_optional_finished_on(cls, v: object) -> object:
        return _normalize_finished_on(v)  # type: ignore[arg-type]

    @field_validator("updated_at", mode="before")
    @classmethod
    def parse_optional_updated_at(cls, v: object) -> object:
        if v is None:
            return None
        return _normalize_utc_datetime(v)  # type: ignore[arg-type]


class ReadingStatusUpdateSchema(BaseModel):
    """
    Esquema Pydantic para cambiar el estado de lectura (y opcionalmente finished_on) de una lectura.
    Valida que el estado proporcionado pertenezca a los valores permitidos en la BD:
    'ACTIVE', 'PENDING' o 'BLOCKED'.
    """

    reading_status: ReadingStatus = Field(
        ...,
        description="Nuevo estado de lectura: in_progress, completed, abandoned, paused",
    )
    finished_on: date | None = Field(
        default=None,
        description="Fecha de término si pasa a 'completed' o 'abandoned'",
    )
    updated_at: datetime | None = Field(
        default=None,
        description="Marca de tiempo ISO/UTC para Last-Write-Wins",
    )

    @field_validator("finished_on", mode="before")
    @classmethod
    def parse_status_finished_on(cls, v: object) -> object:
        return _normalize_finished_on(v)  # type: ignore[arg-type]

    @field_validator("updated_at", mode="before")
    @classmethod
    def parse_status_updated_at(cls, v: object) -> object:
        if v is None:
            return None
        return _normalize_utc_datetime(v)  # type: ignore[arg-type]


class ReadingResponseSchema(BaseModel):
    """Esquema Pydantic para la respuesta de un lectura (datos de salida)."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    title: str
    author: str
    format: ReadingFormat
    language: ReadingLanguage
    started_on: date
    finished_on: date | None
    reading_status: ReadingStatus
    created_at: datetime
    updated_at: datetime
    sync_status: SyncStatus
    is_deleted: bool


class ReadingSyncItemSchema(ReadingBaseSchema):
    """Elemento de sincronización con id y timestamps obligatorios para Last-Write-Wins."""

    id: str = Field(..., min_length=1, max_length=36)
    created_at: datetime
    updated_at: datetime
    sync_status: SyncStatus = "synced"
    is_deleted: bool = False

    @field_validator("created_at", "updated_at", mode="before")
    @classmethod
    def parse_required_utc(cls, v: object) -> object:
        return _normalize_utc_datetime(v)  # type: ignore[arg-type]


class ReadingSyncBatchSchema(BaseModel):
    """Lote de sincronización manual entre cliente local y backend."""

    items: list[ReadingSyncItemSchema] = Field(default_factory=list)
