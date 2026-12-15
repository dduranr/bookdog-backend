import os
from dotenv import load_dotenv

# Carga las variables de entorno definidas en el archivo .env al sistema operativo
# para que puedan ser leídas de forma segura mediante os.getenv().
load_dotenv()

# ==============================================================================
# Módulo de Configuración (app/core/config.py)
# ==============================================================================
# ¿Por qué se define la constante DATABASE_URL aquí y también en el archivo .env?
# 
# 1. ¿Por qué en el archivo .env?
#    El archivo '.env' actúa como un almacén externo (fuente de verdad) para 
#    separar la configuración del código fuente. Esto permite cambiar credenciales,
#    puertos o nombres de bases de datos sin modificar ni recompilar el código de 
#    la aplicación (ideal para diferentes entornos como desarrollo, pruebas o producción).
#
# 2. ¿Por qué se vuelve a definir/cargar aquí en config.py?
#    Python no puede leer directamente un archivo '.env' plano para usarlo en el código
#    sin ayuda. Por ello, este módulo utiliza 'python-dotenv' para leer el archivo 
#    '.env', extraer la variable 'DATABASE_URL' y asignarla a una constante de Python 
#    exportable. Además, incluye un valor por defecto (fallback) en caso de que 
#    el archivo '.env' no esté presente.
#
# De esta forma, el archivo '.env' guarda el valor físico de configuración y 
# 'config.py' centraliza y valida su acceso para el resto de los módulos de la aplicación.
# ==============================================================================
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres18@localhost:5432/fastapi")
