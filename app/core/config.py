import os
from dotenv import load_dotenv

# Carga las variables de entorno definidas en el archivo .env al sistema operativo
# para que puedan ser leídas de forma segura mediante os.getenv().
load_dotenv()

# ==============================================================================
# Módulo de Configuración Dinámica (app/core/config.py)
# ==============================================================================
# Permite alternar de forma transparente entre PostgreSQL local y la nube (Neon.com)
# mediante la variable booleana USE_CLOUD_DB en el archivo .env.
# ==============================================================================

API_SECRET_KEY: str = os.getenv("API_SECRET_KEY")

USE_CLOUD_DB = os.getenv("USE_CLOUD_DB", "false").lower() in ("true", "1", "t", "yes")
API_V1_STR: str = os.getenv("API_V1_STR", "/api/v1")

LOCAL_DATABASE_URL = os.getenv("DATABASE_URL")
CLOUD_DATABASE_URL = os.getenv("CLOUD_DATABASE_URL_POOLED", os.getenv("CLOUD_DATABASE_URL"))

DATABASE_URL = (CLOUD_DATABASE_URL) if USE_CLOUD_DB else LOCAL_DATABASE_URL
