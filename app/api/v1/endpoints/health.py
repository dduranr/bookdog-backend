from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.core.database import get_db

# ==============================================================================
# Router y Endpoint de Salud del Sistema (app/api/v1/endpoints/health.py)
# ==============================================================================
# Este módulo define el endpoint HTTP GET /health para realizar verificaciones 
# de estado (Health Check) de la aplicación y su conectividad con la base de datos.
# ==============================================================================

router = APIRouter(tags=["health"])


@router.get("/health", status_code=status.HTTP_200_OK)
def health_check(db: Session = Depends(get_db)):
    """
    Endpoint HTTP GET /health para comprobar el estado de salud del sistema.

    Lógica detrás del endpoint:
    - Ejecuta una consulta SQL ligera y rápida ('SELECT 1') contra la base de datos 
      a través de la sesión inyectada por SQLAlchemy.
    - Si la consulta se ejecuta con éxito, confirma que la base de datos está activa 
      y respondiendo correctamente.
    - Si la conexión falla, captura la excepción y retorna un error HTTP 500 Service Unavailable.

    Args:
        db (Session): Sesión de base de datos inyectada mediante dependencias de FastAPI. Depends() es el mecanismo de inyección de dependencias propio de FastAPI. Le dice a FastAPI: "antes de ejecutar health_check, llama a la función get_db, obtén lo que produce y pásamelo como argumento db.

    Returns:
        dict: Diccionario indicando el estado operativo `{"status": "ok"}`.

    Raises:
        HTTPException (500 Internal Server Error): Si la base de datos no está accesible.
    """
    try:
        # Ejecuta una consulta de prueba ultraligera para verificar la conectividad con la BD
        db.execute(text("SELECT 1"))
        return {"status": "ok"}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database connection failed: {str(e)}",
        )
