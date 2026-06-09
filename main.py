import logging
import os
import sys
from dotenv import load_dotenv
from sqlalchemy import text

from config.database import get_engine
from src.extract.extract import extract_from_csv
from src.transform.transform import transform_data
from src.load.load import load_data, log_execution

logging.basicConfig(level=logging.INFO, format='%(asctime)s - [%(levelname)s] - %(message)s')
logger = logging.getLogger("ETL_Main")

def execute_sql_file(engine, sql_file_path):
    """Utilidad para ejecutar archivos .sql (DDL)"""
    with open(sql_file_path, 'r', encoding='utf-8') as f:
        sql_script = f.read()
    
    with engine.begin() as conn:
        for statement in sql_script.split(';'):
            if statement.strip():
                conn.execute(text(statement))

def load_fact_table(engine):
    """
    ELT: Cruza las tablas stg_co2_emissions y stg_energy_mix
    basándose en el iso_code (dim_country) y el record_year (dim_date).
    """
    logger.info("Ejecutando ELT para la tabla de hechos...")
    elt_query = text("""
        INSERT IGNORE INTO fact_climate_energy (
            country_sk, date_sk, 
            co2_emissions_mt, population_millions, co2_per_capita_t,
            renewables_total_pct, fossil_total_pct, solar_pct, wind_pct
        )
        SELECT 
            c.country_sk,
            d.date_sk,
            co2.co2_emissions_mt,
            co2.population_millions,
            co2.co2_per_capita_t,
            eng.renewables_total_pct,
            eng.fossil_total_pct,
            eng.solar_pct,
            eng.wind_pct
        FROM stg_co2_emissions co2
        -- Hacemos LEFT JOIN por si algún país tiene datos de CO2 pero no de Energía
        LEFT JOIN stg_energy_mix eng ON co2.iso_code = eng.iso_code AND co2.record_year = eng.record_year
        JOIN dim_country c ON co2.iso_code = c.iso_code
        JOIN dim_date d ON co2.record_year = d.record_year;
    """)
    with engine.begin() as conn:
        result = conn.execute(elt_query)
        logger.info(f"ELT completado. Filas insertadas: {result.rowcount}")
        return result.rowcount

def main():
    logger.info("=== INICIANDO PIPELINE ETL (MULTI-SOURCE) ===")
    load_dotenv()
    
    # 1. Setup
    try:
        engine = get_engine()
        # Opcional: Descomentar las siguientes 2 lineas si quieres que Python ejecute los CREATE TABLES por ti
        # execute_sql_file(engine, 'sql/02_create_staging_tables.sql')
        # execute_sql_file(engine, 'sql/03_create_dwh_tables.sql')
        log_execution(engine, step="PIPELINE_START", status="STARTED")
    except Exception as e:
        logger.critical(f"Error en setup: {e}")
        sys.exit(1)

    # 2. Extract
    try:
        raw_data = extract_from_csv()
        log_execution(engine, step="EXTRACT", status="SUCCESS")
    except Exception as e:
        log_execution(engine, step="EXTRACT", status="FAILED", error=str(e))
        sys.exit(1)

    # 3. Transform
    try:
        transformed_data = transform_data(raw_data)
        log_execution(engine, step="TRANSFORM", status="SUCCESS")
    except Exception as e:
        log_execution(engine, step="TRANSFORM", status="FAILED", error=str(e))
        sys.exit(1)

    # 4. Load Staging & Dims
    try:
        rows = load_data(engine, transformed_data)
        log_execution(engine, step="LOAD_STG_DIM", status="SUCCESS", rows=rows)
    except Exception as e:
        log_execution(engine, step="LOAD_STG_DIM", status="FAILED", error=str(e))
        sys.exit(1)
        
    # 5. ELT Facts
    try:
        fact_rows = load_fact_table(engine)
        log_execution(engine, step="LOAD_FACTS", status="SUCCESS", rows=fact_rows)
    except Exception as e:
        log_execution(engine, step="LOAD_FACTS", status="FAILED", error=str(e))
        sys.exit(1)

    log_execution(engine, step="PIPELINE_END", status="SUCCESS")
    logger.info("=== PIPELINE COMPLETADO EXITOSAMENTE ===")

if __name__ == "__main__":
    main()
