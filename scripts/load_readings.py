import json
import re
from datetime import date, datetime, timezone
from pathlib import Path
import sys

# Asegurar que el directorio raíz está en PYTHONPATH
ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT_DIR))

from app.core.database import SessionLocal
from app.models.reading import ReadingModel


def normalize_author(author: str) -> str:
    """Normaliza nombres de autores para resolver variaciones sucias del legacy JSON."""
    if not author:
        return "Desconocido"
    
    cleaned = author.strip()
    
    # Mapeo de normalización específica para variaciones conocidas en el histórico
    author_mapping = {
        "Philip K, Dick": "Philip K. Dick",
        "Philip Dick": "Philip K. Dick",
        "Wells, H. G.": "H. G. Wells",
        "Wells, H. G": "H. G. Wells",
        "H.G. Wells": "H. G. Wells",
        "H. G. Wells": "H. G. Wells",
        "Kurt Vonnegut Jr.": "Kurt Vonnegut",
        "Kurt Vonnegut Jr": "Kurt Vonnegut",
        "Kurt Vonnegut": "Kurt Vonnegut",
        "Heinrich Heinr": "Heinrich Heine",
    }
    
    if cleaned in author_mapping:
        return author_mapping[cleaned]
    
    cleaned = re.sub(r'\s+', ' ', cleaned)
    return cleaned


def normalize_title(title: str) -> str:
    """Normaliza títulos de libros."""
    if not title:
        return "Sin título"
    
    cleaned = title.strip()
    
    # Mapeo de normalización específica para títulos con errores en el histórico
    title_mapping = {
        "2br02b": "2 B R 0 2 B",
        "2 B R 0 2 B": "2 B R 0 2 B",
        "Interpretation de la idea de Dios en Berkeley": "Interpretación de la idea de Dios en Berkeley",
        "la filosofía": "La filosofía",
        "AEpyornis island": "Aepyornis island",
    }
    
    if cleaned in title_mapping:
        return title_mapping[cleaned]
    
    return re.sub(r'\s+', ' ', cleaned)



def parse_date(date_str: str | None) -> date | None:
    """Convierte cadenas de fecha YYYY-MM-DD, manejando '0000-00-00' o nulos."""
    if not date_str:
        return None
    cleaned = date_str.strip()
    if cleaned in ("", "0000-00-00", "null", "None"):
        return None
    try:
        return date.fromisoformat(cleaned)
    except ValueError:
        return None


def parse_legacy_timestamp(ts_str: str | None) -> datetime:
    """Convierte timestamps de creación/modificación legacy, asumiendo UTC-6 si no tienen offset."""
    if not ts_str:
        return datetime.now(timezone.utc)
    
    cleaned = ts_str.strip()
    if len(cleaned) == 10:
        try:
            d = date.fromisoformat(cleaned)
            return datetime(d.year, d.month, d.day, 0, 0, 0, tzinfo=timezone.utc)
        except ValueError:
            pass
            
    try:
        if cleaned.endswith("Z"):
            dt = datetime.fromisoformat(cleaned.replace("Z", "+00:00"))
        else:
            if "+" not in cleaned and "-" not in cleaned[10:]:
                cleaned += "-06:00"
            dt = datetime.fromisoformat(cleaned)
        return dt.astimezone(timezone.utc)
    except Exception:
        return datetime.now(timezone.utc)


def main():
    json_path = ROOT_DIR / "scripts" / "readings-history.json"
    if not json_path.exists():
        print(f"Error: No se encontró el archivo JSON en {json_path}")
        return

    print(f"Leyendo datos desde {json_path}...")
    with open(json_path, "r", encoding="utf-8") as f:
        raw_data = json.load(f)

    print(f"Se encontraron {len(raw_data)} registros en el JSON legacy.")

    db = SessionLocal()
    imported_count = 0
    updated_count = 0

    try:
        for item in raw_data:
            item_id = str(item.get("id"))
            title = normalize_title(item.get("nombre"))
            author = normalize_author(item.get("autor"))
            
            try:
                fmt = int(item.get("formato", 1))
            except (ValueError, TypeError):
                fmt = 1
            if fmt not in (1, 2):
                fmt = 1

            lang = item.get("idioma", "es").strip().lower()
            if lang not in ("es", "en"):
                lang = "es"

            started_on = parse_date(item.get("comenzado"))
            if not started_on:
                started_on = date(2020, 1, 1)

            finished_on = parse_date(item.get("terminado"))

            if finished_on:
                reading_status = "completed"
            else:
                reading_status = "in_progress"

            created_at = parse_legacy_timestamp(item.get("creado"))
            updated_at = parse_legacy_timestamp(item.get("modificado"))

            existing_reading = db.query(ReadingModel).filter(ReadingModel.id == item_id).first()

            if not existing_reading:
                existing_reading = db.query(ReadingModel).filter(
                    ReadingModel.title == title,
                    ReadingModel.author == author,
                    ReadingModel.started_on == started_on
                ).first()

            if existing_reading:
                existing_reading.title = title
                existing_reading.author = author
                existing_reading.format = fmt
                existing_reading.language = lang
                existing_reading.started_on = started_on
                existing_reading.finished_on = finished_on
                existing_reading.reading_status = reading_status
                existing_reading.updated_at = updated_at
                existing_reading.sync_status = "pending"
                updated_count += 1
            else:
                new_reading = ReadingModel(
                    id=item_id,
                    title=title,
                    author=author,
                    format=fmt,
                    language=lang,
                    started_on=started_on,
                    finished_on=finished_on,
                    reading_status=reading_status,
                    created_at=created_at,
                    updated_at=updated_at,
                    sync_status="pending",
                    is_deleted=False
                )
                db.add(new_reading)
                imported_count += 1

        db.commit()
        print(f"¡Carga completada exitosamente!")
        print(f"  - Nuevos registros insertados: {imported_count}")
        print(f"  - Registros actualizados / normalizados: {updated_count}")
        print(f"  - Total procesados: {imported_count + updated_count}")

    except Exception as e:
        db.rollback()
        print(f"Error durante la importación: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()
