USE climate_dwh;

-- Dimensión: País
CREATE TABLE IF NOT EXISTS dim_country (
    country_sk INT AUTO_INCREMENT PRIMARY KEY,
    iso_code VARCHAR(10) UNIQUE NOT NULL,
    country_name VARCHAR(100) NOT NULL,
    region VARCHAR(100),
    continent VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- Dimensión: Tiempo
CREATE TABLE IF NOT EXISTS dim_date (
    date_sk INT PRIMARY KEY,
    record_year INT NOT NULL,
    decade VARCHAR(10) NOT NULL,
    is_leap_year BOOLEAN
);

-- Tabla de Hechos: Clima y Energía (Actualizada)
DROP TABLE IF EXISTS fact_climate_energy;
CREATE TABLE fact_climate_energy (
    fact_id INT AUTO_INCREMENT PRIMARY KEY,
    country_sk INT NOT NULL,
    date_sk INT NOT NULL,
    co2_emissions_mt DECIMAL(15, 4),
    population_millions DECIMAL(15, 4),
    co2_per_capita_t DECIMAL(15, 4),
    renewables_total_pct DECIMAL(10, 4),
    fossil_total_pct DECIMAL(10, 4),
    solar_pct DECIMAL(10, 4),
    wind_pct DECIMAL(10, 4),
    load_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (country_sk) REFERENCES dim_country(country_sk),
    FOREIGN KEY (date_sk) REFERENCES dim_date(date_sk),
    UNIQUE KEY uk_country_date (country_sk, date_sk)
);
