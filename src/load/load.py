import pandas as pd
from sqlalchemy import text
import logging

logger = logging.getLogger(__name__)

def log_execution(engine, step: str, status: str, rows: int = 0, error: str = ""):
    query = text("""
        INSERT INTO etl_execution_log (pipeline_step, status, rows_processed, error_message, start_time, end_time)
        VALUES (:step, :status, :rows, :error, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
    """)
    with engine.begin() as conn:
        conn.execute(query, {"step": step, "status": status, "rows": rows, "error": str(error)[:1000]})

def load_staging(engine, stg_co2: pd.DataFrame, stg_energy: pd.DataFrame):
    """Carga datos a las tablas Staging."""
    logger.info("Cargando tablas Staging (Truncate & Load)...")
    try:
        # Reemplazamos/Truncamos los datos de la sesión anterior
        stg_co2.to_sql('stg_co2_emissions', con=engine, if_exists='replace', index=False, method='multi', chunksize=1000)
        stg_energy.to_sql('stg_energy_mix', con=engine, if_exists='replace', index=False, method='multi', chunksize=1000)
        logger.info(f"Staging CO2: {len(stg_co2)} rows. Staging Energy: {len(stg_energy)} rows.")
    except Exception as e:
        logger.error(f"Error cargando Staging: {e}")
        raise

def load_dimensions(engine, dim_country_pd: pd.DataFrame, dim_date_pd: pd.DataFrame):
    logger.info("Cargando Dimensiones...")
    with engine.begin() as conn:
        # Dim Date
        if not dim_date_pd.empty:
            for _, row in dim_date_pd.iterrows():
                query_date = text("""
                    INSERT IGNORE INTO dim_date (date_sk, record_year, decade, is_leap_year)
                    VALUES (:date_sk, :record_year, :decade, :is_leap_year)
                """)
                conn.execute(query_date, row.to_dict())
                
        # Dim Country
        if not dim_country_pd.empty:
            for _, row in dim_country_pd.iterrows():
                query_country = text("""
                    INSERT INTO dim_country (iso_code, country_name, region, continent)
                    VALUES (:iso_code, :country_name, :region, :continent)
                    ON DUPLICATE KEY UPDATE 
                        country_name = VALUES(country_name),
                        region = VALUES(region)
                """)
                conn.execute(query_country, row.to_dict())
    logger.info("Dimensiones cargadas.")

def load_data(engine, transformed_data: dict) -> int:
    try:
        pd_co2 = transformed_data["stg_co2"].to_pandas()
        pd_energy = transformed_data["stg_energy"].to_pandas()
        pd_dim_country = transformed_data["dim_country"].to_pandas()
        pd_dim_date = transformed_data["dim_date"].to_pandas()
        
        load_staging(engine, pd_co2, pd_energy)
        load_dimensions(engine, pd_dim_country, pd_dim_date)
        
        return len(pd_co2) + len(pd_energy)
    except Exception as e:
        logger.error(f"Error en carga: {e}")
        raise
