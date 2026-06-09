USE climate_dwh;

DROP TABLE IF EXISTS stg_co2_emissions;
CREATE TABLE stg_co2_emissions (
    stg_id INT AUTO_INCREMENT PRIMARY KEY,
    record_year INT,
    country_name VARCHAR(100),
    iso_code VARCHAR(10),
    region VARCHAR(100),
    co2_emissions_mt DECIMAL(15, 4),
    population_millions DECIMAL(15, 4),
    co2_per_capita_t DECIMAL(15, 4),
    co2_intensity_kg_per_gdp_usd DECIMAL(15, 4),
    load_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

DROP TABLE IF EXISTS stg_energy_mix;
CREATE TABLE stg_energy_mix (
    stg_id INT AUTO_INCREMENT PRIMARY KEY,
    record_year INT,
    country_name VARCHAR(100),
    iso_code VARCHAR(10),
    region VARCHAR(100),
    renewables_total_pct DECIMAL(10, 4),
    fossil_total_pct DECIMAL(10, 4),
    solar_pct DECIMAL(10, 4),
    wind_pct DECIMAL(10, 4),
    hydro_pct DECIMAL(10, 4),
    nuclear_pct DECIMAL(10, 4),
    load_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
