USE climate_dwh;

-- =====================================================
-- ELIMINAR TABLAS EN ORDEN CORRECTO (hijas primero)
-- =====================================================
SET FOREIGN_KEY_CHECKS = 0;

DROP TABLE IF EXISTS fact_climate_events;
DROP TABLE IF EXISTS fact_carbon_prices;
DROP TABLE IF EXISTS fact_temperature_anomaly;
DROP TABLE IF EXISTS fact_energy_mix;
DROP TABLE IF EXISTS fact_co2_emissions;
DROP TABLE IF EXISTS fact_climate_energy;

DROP VIEW IF EXISTS vw_global_emissions_yearly;
DROP VIEW IF EXISTS vw_top_emitters_yearly;
DROP VIEW IF EXISTS vw_renewables_progress;
DROP VIEW IF EXISTS vw_global_temperature;
DROP VIEW IF EXISTS vw_eu_ets_prices;

DROP TABLE IF EXISTS dim_event_type;
DROP TABLE IF EXISTS dim_carbon_market;
DROP TABLE IF EXISTS dim_region;
DROP TABLE IF EXISTS dim_date;
DROP TABLE IF EXISTS dim_country;

SET FOREIGN_KEY_CHECKS = 1;

-- =====================================================
-- DIMENSIONES
-- =====================================================

CREATE TABLE dim_country (
    country_sk INT AUTO_INCREMENT PRIMARY KEY,
    iso_code VARCHAR(10) UNIQUE NOT NULL,
    country_name VARCHAR(100) NOT NULL,
    region VARCHAR(100),
    continent VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

CREATE TABLE dim_date (
    date_sk INT PRIMARY KEY,
    record_year INT NOT NULL,
    record_month INT,
    record_year_month VARCHAR(7),
    decade VARCHAR(10) NOT NULL,
    is_leap_year BOOLEAN
);

CREATE TABLE dim_region (
    region_sk INT AUTO_INCREMENT PRIMARY KEY,
    region_name VARCHAR(50) UNIQUE NOT NULL
);

CREATE TABLE dim_carbon_market (
    market_sk INT AUTO_INCREMENT PRIMARY KEY,
    market_name VARCHAR(50) UNIQUE NOT NULL,
    currency VARCHAR(10),
    country VARCHAR(50)
);

CREATE TABLE dim_event_type (
    event_type_sk INT AUTO_INCREMENT PRIMARY KEY,
    event_type_name VARCHAR(50) UNIQUE NOT NULL,
    category VARCHAR(50)
);

-- =====================================================
-- TABLAS DE HECHOS
-- =====================================================

CREATE TABLE fact_co2_emissions (
    fact_id INT AUTO_INCREMENT PRIMARY KEY,
    country_sk INT NOT NULL,
    date_sk INT NOT NULL,
    co2_emissions_mt DECIMAL(15, 4),
    co2_per_capita_t DECIMAL(15, 4),
    population_millions DECIMAL(15, 4),
    gdp_billions DECIMAL(15, 2),
    load_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (country_sk) REFERENCES dim_country(country_sk),
    FOREIGN KEY (date_sk) REFERENCES dim_date(date_sk),
    UNIQUE KEY uk_country_year (country_sk, date_sk)
);

CREATE TABLE fact_energy_mix (
    fact_id INT AUTO_INCREMENT PRIMARY KEY,
    country_sk INT NOT NULL,
    date_sk INT NOT NULL,
    coal_pct DECIMAL(10, 4),
    gas_pct DECIMAL(10, 4),
    nuclear_pct DECIMAL(10, 4),
    solar_pct DECIMAL(10, 4),
    wind_pct DECIMAL(10, 4),
    hydro_pct DECIMAL(10, 4),
    renewables_total_pct DECIMAL(10, 4),
    fossil_total_pct DECIMAL(10, 4),
    load_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (country_sk) REFERENCES dim_country(country_sk),
    FOREIGN KEY (date_sk) REFERENCES dim_date(date_sk),
    UNIQUE KEY uk_energy_country_year (country_sk, date_sk)
);

CREATE TABLE fact_temperature_anomaly (
    fact_id INT AUTO_INCREMENT PRIMARY KEY,
    region_sk INT NOT NULL,
    date_sk INT NOT NULL,
    temp_anomaly_c DECIMAL(10, 4),
    co2_ppm DECIMAL(10, 4),
    load_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (region_sk) REFERENCES dim_region(region_sk),
    FOREIGN KEY (date_sk) REFERENCES dim_date(date_sk),
    UNIQUE KEY uk_region_date (region_sk, date_sk)
);

CREATE TABLE fact_carbon_prices (
    fact_id INT AUTO_INCREMENT PRIMARY KEY,
    market_sk INT NOT NULL,
    date_sk INT NOT NULL,
    price DECIMAL(10, 2),
    load_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (market_sk) REFERENCES dim_carbon_market(market_sk),
    FOREIGN KEY (date_sk) REFERENCES dim_date(date_sk),
    UNIQUE KEY uk_market_date (market_sk, date_sk)
);

CREATE TABLE fact_climate_events (
    event_id INT AUTO_INCREMENT PRIMARY KEY,
    event_type_sk INT NOT NULL,
    date_sk INT NOT NULL,
    description VARCHAR(500),
    region VARCHAR(100),
    severity_score INT,
    economic_impact_billions DECIMAL(15, 2),
    load_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (event_type_sk) REFERENCES dim_event_type(event_type_sk),
    FOREIGN KEY (date_sk) REFERENCES dim_date(date_sk)
);

-- =====================================================
-- VISTAS
-- =====================================================

CREATE VIEW vw_global_emissions_yearly AS
SELECT 
    d.record_year as Year,
    SUM(e.co2_emissions_mt) as Total_CO2,
    AVG(e.co2_per_capita_t) as Avg_CO2_Per_Capita,
    COUNT(DISTINCT c.country_sk) as Countries_Count
FROM fact_co2_emissions e
JOIN dim_date d ON e.date_sk = d.date_sk
JOIN dim_country c ON e.country_sk = c.country_sk
GROUP BY d.record_year
ORDER BY d.record_year;

CREATE VIEW vw_top_emitters_yearly AS
SELECT 
    d.record_year as Year,
    c.country_name as Country,
    c.iso_code as ISO3,
    SUM(e.co2_emissions_mt) as CO2_Emissions
FROM fact_co2_emissions e
JOIN dim_date d ON e.date_sk = d.date_sk
JOIN dim_country c ON e.country_sk = c.country_sk
GROUP BY d.record_year, c.country_name, c.iso_code
ORDER BY d.record_year, CO2_Emissions DESC;

CREATE VIEW vw_renewables_progress AS
SELECT 
    d.record_year as Year,
    c.country_name as Country,
    AVG(em.renewables_total_pct) as Renewables_Pct,
    AVG(em.fossil_total_pct) as Fossil_Pct,
    AVG(em.solar_pct) as Solar_Pct,
    AVG(em.wind_pct) as Wind_Pct,
    AVG(em.nuclear_pct) as Nuclear_Pct
FROM fact_energy_mix em
JOIN dim_date d ON em.date_sk = d.date_sk
JOIN dim_country c ON em.country_sk = c.country_sk
GROUP BY d.record_year, c.country_name;

CREATE VIEW vw_global_temperature AS
SELECT 
    d.record_year as Year,
    d.record_month as Month,
    t.temp_anomaly_c,
    t.co2_ppm
FROM fact_temperature_anomaly t
JOIN dim_date d ON t.date_sk = d.date_sk
JOIN dim_region r ON t.region_sk = r.region_sk
WHERE r.region_name = 'Global'
ORDER BY d.record_year, d.record_month;

CREATE VIEW vw_eu_ets_prices AS
SELECT 
    d.record_year as Year,
    d.record_month as Month,
    cp.price,
    m.currency
FROM fact_carbon_prices cp
JOIN dim_date d ON cp.date_sk = d.date_sk
JOIN dim_carbon_market m ON cp.market_sk = m.market_sk
WHERE m.market_name = 'EU_ETS'
ORDER BY d.record_year, d.record_month;