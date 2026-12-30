import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.core.database import SessionLocal
from app.models.reading import ReadingModel
from app.core.config import API_SECRET_KEY, API_V1_STR

client = TestClient(app)

# Token por defecto para autenticación en las pruebas
AUTH_HEADERS = {"Authorization": f"Bearer {API_SECRET_KEY}"}


@pytest.fixture(autouse=True)
def clean_database():
    """Limpia la tabla readings antes y después de cada test contra PostgreSQL."""
    db = SessionLocal()
    try:
        db.query(ReadingModel).delete()
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
    yield
    db = SessionLocal()
    try:
        db.query(ReadingModel).delete()
        db.commit()
    except Exception:
        db.rollback()
    finally:
        db.close()


def test_authentication_protection():
    """Verifica que los endpoints rechacen peticiones sin token o con token inválido (401 Unauthorized)."""
    # 1. Sin cabecera Authorization
    response_no_auth = client.get(f"{API_V1_STR}/health")
    assert response_no_auth.status_code == 401

    # 2. Con token incorrecto
    response_bad_auth = client.get(
        f"{API_V1_STR}/health",
        headers={"Authorization": "Bearer token-falso-malicioso"}
    )
    assert response_bad_auth.status_code == 401


def test_health_check():
    """Verifica el endpoint de salud del sistema contra PostgreSQL con autenticación válida."""
    response = client.get(f"{API_V1_STR}/health", headers=AUTH_HEADERS)
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"


def test_create_reading():
    """Verifica la creación exitosa de una lectura a través de POST /readings."""
    payload = {
        "title": "Fahrenheit 451",
        "author": "Ray Bradbury",
        "format": 1,
        "language": "es",
        "started_on": "2026-01-01",
        "finished_on": "2026-01-10",
        "reading_status": "completed",
        "sync_status": "pending"
    }
    response = client.post(f"{API_V1_STR}/readings", json=payload, headers=AUTH_HEADERS)
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Fahrenheit 451"
    assert data["author"] == "Ray Bradbury"
    assert data["reading_status"] == "completed"
    assert data["sync_status"] == "pending"
    assert "id" in data


def test_get_readings_list():
    """Verifica la obtención de la lista de lecturas y los filtros opcionales."""
    client.post(f"{API_V1_STR}/readings", json={
        "title": "Libro A",
        "author": "Autor A",
        "format": 1,
        "language": "es",
        "started_on": "2026-01-01"
    }, headers=AUTH_HEADERS)
    client.post(f"{API_V1_STR}/readings", json={
        "title": "Libro B",
        "author": "Autor B",
        "format": 2,
        "language": "en",
        "started_on": "2026-02-01"
    }, headers=AUTH_HEADERS)

    response = client.get(f"{API_V1_STR}/readings", headers=AUTH_HEADERS)
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 2

    response_filter = client.get(f"{API_V1_STR}/readings?title=Libro%20A", headers=AUTH_HEADERS)
    assert response_filter.status_code == 200
    filtered_data = response_filter.json()
    assert len(filtered_data) == 1
    assert filtered_data[0]["title"] == "Libro A"


def test_get_reading_by_id_and_update():
    """Verifica la consulta por ID y la actualización parcial (PATCH)."""
    create_res = client.post(f"{API_V1_STR}/readings", json={
        "title": "Dune",
        "author": "Frank Herbert",
        "format": 2,
        "language": "en",
        "started_on": "2026-03-01"
    }, headers=AUTH_HEADERS)
    reading_id = create_res.json()["id"]

    get_res = client.get(f"{API_V1_STR}/readings/{reading_id}", headers=AUTH_HEADERS)
    assert get_res.status_code == 200
    assert get_res.json()["title"] == "Dune"

    patch_status_res = client.patch(f"{API_V1_STR}/readings/{reading_id}/status", json={
        "reading_status": "completed",
        "finished_on": "2026-03-15"
    }, headers=AUTH_HEADERS)
    assert patch_status_res.status_code == 200
    assert patch_status_res.json()["reading_status"] == "completed"
    assert patch_status_res.json()["finished_on"] == "2026-03-15"


def test_sync_readings_batch():
    """Verifica la sincronización por lote unidireccional (Last-Write-Wins) en POST /readings/sync."""
    item_id = "5a80ed94-a0eb-4874-8106-bfa9b64d1eff"
    batch_payload = {
        "items": [
            {
                "id": item_id,
                "title": "Sincronizado",
                "author": "Autor Sync",
                "format": 1,
                "language": "es",
                "started_on": "2026-01-01",
                "finished_on": None,
                "reading_status": "in_progress",
                "sync_status": "synced",
                "created_at": "2026-01-01T00:00:00Z",
                "updated_at": "2026-01-01T12:00:00Z",
                "is_deleted": False
            }
        ]
    }
    response = client.post(f"{API_V1_STR}/readings/sync", json=batch_payload, headers=AUTH_HEADERS)
    assert response.status_code == 200
    assert response.json()["processed_count"] == 1

    get_res = client.get(f"{API_V1_STR}/readings/{item_id}", headers=AUTH_HEADERS)
    assert get_res.status_code == 200
    assert get_res.json()["title"] == "Sincronizado"
