import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
import logging

# Configurar logging básico
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def get_engine():
    """Crea y retorna el engine de SQLAlchemy para MySQL."""
    load_dotenv()
    
    user = os.getenv("DB_USER")
    password = os.getenv("DB_PASSWORD")
    host = os.getenv("DB_HOST", "localhost")
    port = os.getenv("DB_PORT", "3306")
    database = os.getenv("DB_NAME", "climate_dwh")
    
    if not all([user, password, host, database]):
        logger.error("Faltan credenciales de base de datos en el archivo .env")
        raise ValueError("Configuración de Base de Datos Incompleta.")
        
    connection_string = f"mysql+pymysql://{user}:{password}@{host}:{port}/{database}"
    
    try:
        engine = create_engine(connection_string)
        logger.info("Engine de SQLAlchemy creado exitosamente.")
        return engine
    except Exception as e:
        logger.error(f"Error al crear el engine: {e}")
        raise
