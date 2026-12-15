from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from app.core.config import DATABASE_URL

# ==============================================================================
# Configuración del Motor de Base de Datos y Sesiones (app/core/database.py)
# ==============================================================================
# Este módulo gestiona la conexión con la base de datos utilizando SQLAlchemy:
#
# 1. engine (Motor SQLAlchemy):
#    Es el punto central de comunicación con la base de datos. Se crea a partir 
#    de la URL de conexión (DATABASE_URL) y gestionadores de pools de conexiones.
#
# 2. SessionLocal (Fábrica de Sesiones):
#    Configura y crea sesiones de base de datos individuales (instancias de 
#    Session) que se utilizan para ejecutar transacciones (consultas, altas, 
#    modificaciones y bajas). Se configura con autocommit=False y autoflush=False 
#    para garantizar el control explícito de las transacciones.
#
# 3. Base (Clase Base Declarativa):
#    Clase base de la cual heredarán todos los modelos ORM del sistema (como 
#    BookReadingModel). Permite a SQLAlchemy mapear las clases de Python con las 
#    tablas relacionales de la base de datos.
#
# 4. get_db() (Inyección de Dependencias para FastAPI):
#    Función generadora diseñada para ser utilizada con el sistema de inyección 
#    de dependencias de FastAPI mediante `Depends(get_db)`. Su funcionamiento es:
#    - Abre una nueva sesión de base de datos (SessionLocal) al iniciar la solicitud HTTP.
#    - Entrega (`yield`) la sesión al endpoint para que ejecute la lógica CRUD.
#    - Garantiza mediante el bloque `finally` el cierre seguro de la conexión 
#    , evitando fugas de recursos independientemente de si la solicitud finaliza con 
#    éxito o si ocurre una excepción.
# ==============================================================================

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """Dependency to get database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

