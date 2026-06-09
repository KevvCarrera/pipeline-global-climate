import polars as pl
import logging
import os

logger = logging.getLogger(__name__)

def extract_from_csv() -> dict:
    """
    Extrae datos de los archivos CSV principales.
    Retorna un diccionario con ambos DataFrames.
    """
    co2_path = os.path.join("data", "raw", "co2_emissions_yearly.csv")
    energy_path = os.path.join("data", "raw", "energy_mix_yearly.csv")
    
    logger.info("Iniciando extracción de múltiples CSVs...")
    
    if not os.path.exists(co2_path) or not os.path.exists(energy_path):
        logger.error("No se encontraron los archivos CSV requeridos en data/raw/")
        raise FileNotFoundError("Archivos faltantes en data/raw/")
        
    try:
        df_co2 = pl.read_csv(co2_path, infer_schema_length=10000)
        df_energy = pl.read_csv(energy_path, infer_schema_length=10000)
        
        logger.info(f"Extracción CO2: {df_co2.height} filas. Extracción Energía: {df_energy.height} filas.")
        
        return {
            "co2": df_co2,
            "energy": df_energy
        }
    except Exception as e:
        logger.error(f"Error durante la extracción: {e}")
        raise
