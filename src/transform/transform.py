import polars as pl
import logging

logger = logging.getLogger(__name__)

def transform_data(raw_data: dict) -> dict:
    """
    Aplica transformaciones a los DataFrames separados y crea dimensiones unificadas.
    """
    logger.info("Iniciando transformación de datos (Integración)...")
    
    df_co2 = raw_data["co2"]
    df_energy = raw_data["energy"]
    
    # 1. Renombrar columnas para la BD
    df_co2 = df_co2.rename({"iso3": "iso_code", "year": "record_year"})
    df_energy = df_energy.rename({"iso3": "iso_code", "year": "record_year"})
    
    # 2. Generación de Dimensiones (Unificando países de ambos DF)
    logger.info("Generando dimensiones unificadas...")
    
    # DIM_COUNTRY (Unimos listas de países únicos de ambos archivos)
    countries_co2 = df_co2.select(['iso_code', 'country', 'region']).drop_nulls(subset=['iso_code'])
    countries_energy = df_energy.select(['iso_code', 'country', 'region']).drop_nulls(subset=['iso_code'])
    
    dim_country = pl.concat([countries_co2, countries_energy]).unique(subset=['iso_code'])
    dim_country = dim_country.rename({"country": "country_name"})
    dim_country = dim_country.with_columns(pl.lit('Unknown').alias('continent')) # Placeholder
    
    # DIM_DATE (Unimos años únicos)
    years_co2 = df_co2.select(['record_year'])
    years_energy = df_energy.select(['record_year'])
    
    dim_date = pl.concat([years_co2, years_energy]).unique().drop_nulls()
    dim_date = dim_date.with_columns([
        pl.col('record_year').alias('date_sk'),
        ((pl.col('record_year') // 10) * 10).cast(pl.Utf8).alias('decade'),
        ((pl.col('record_year') % 4 == 0) & ((pl.col('record_year') % 100 != 0) | (pl.col('record_year') % 400 == 0))).alias('is_leap_year')
    ])
    
    # 3. Preparación de Staging (Relleno de nulos)
    df_co2_staging = df_co2.with_columns(pl.all().fill_null(0))
    df_co2_staging = df_co2_staging.rename({"country": "country_name"})
    
    df_energy_staging = df_energy.with_columns(pl.all().fill_null(0))
    df_energy_staging = df_energy_staging.rename({"country": "country_name"})
    
    logger.info("Transformación completada.")
    return {
        "stg_co2": df_co2_staging,
        "stg_energy": df_energy_staging,
        "dim_country": dim_country,
        "dim_date": dim_date
    }
