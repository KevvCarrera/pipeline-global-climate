USE climate_dwh;

-- =====================================================
-- DATOS DE MUESTRA
-- =====================================================

-- Regiones
INSERT INTO dim_region (region_name) VALUES 
('Global'), ('Arctic'), ('Europe'), ('North_America'), ('Asia'), 
('Tropics'), ('Northern_Hemisphere'), ('Southern_Hemisphere');

-- Mercados de carbono
INSERT INTO dim_carbon_market (market_name, currency, country) VALUES 
('EU_ETS', 'EUR', 'European Union'),
('California', 'USD', 'USA'),
('RGGI', 'USD', 'USA'),
('UK_ETS', 'GBP', 'United Kingdom'),
('China_ETS', 'CNY', 'China');

-- Tipos de eventos
INSERT INTO dim_event_type (event_type_name, category) VALUES 
('policy', 'policy'),
('hurricane', 'weather'),
('wildfire', 'weather'),
('flood', 'weather'),
('heatwave', 'weather'),
('drought', 'weather'),
('tsunami', 'natural'),
('earthquake', 'natural'),
('temperature', 'climate');

-- Países
INSERT INTO dim_country (iso_code, country_name, region, continent) VALUES
('CHN', 'China', 'Asia', 'Asia'),
('USA', 'United States', 'North America', 'North America'),
('IND', 'India', 'Asia', 'Asia'),
('RUS', 'Russia', 'Europe', 'Europe'),
('JPN', 'Japan', 'Asia', 'Asia'),
('DEU', 'Germany', 'Europe', 'Europe'),
('GBR', 'United Kingdom', 'Europe', 'Europe'),
('FRA', 'France', 'Europe', 'Europe'),
('CAN', 'Canada', 'North America', 'North America'),
('BRA', 'Brazil', 'South America', 'South America'),
('AUS', 'Australia', 'Oceania', 'Oceania'),
('MEX', 'Mexico', 'North America', 'North America'),
('SAU', 'Saudi Arabia', 'Middle East', 'Asia'),
('IDN', 'Indonesia', 'Asia', 'Asia'),
('ITA', 'Italy', 'Europe', 'Europe'),
('ZAF', 'South Africa', 'Africa', 'Africa'),
('ESP', 'Spain', 'Europe', 'Europe'),
('IRN', 'Iran', 'Middle East', 'Asia'),
('KOR', 'South Korea', 'Asia', 'Asia'),
('TUR', 'Turkey', 'Middle East', 'Asia'),
('POL', 'Poland', 'Europe', 'Europe'),
('NLD', 'Netherlands', 'Europe', 'Europe'),
('EGY', 'Egypt', 'Africa', 'Africa'),
('ARG', 'Argentina', 'South America', 'South America'),
('DNK', 'Denmark', 'Europe', 'Europe'),
('SWE', 'Sweden', 'Europe', 'Europe'),
('NOR', 'Norway', 'Europe', 'Europe'),
('AUT', 'Austria', 'Europe', 'Europe'),
('BEL', 'Belgium', 'Europe', 'Europe'),
('CHE', 'Switzerland', 'Europe', 'Europe');

-- Fechas: generar con procedimiento almacenado
DROP PROCEDURE IF EXISTS sp_generate_dates;
DELIMITER //
CREATE PROCEDURE sp_generate_dates()
BEGIN
    DECLARE v_year INT DEFAULT 2000;
    DECLARE v_month INT;
    DECLARE v_date_sk INT;
    DECLARE v_decade VARCHAR(10);
    DECLARE v_leap BOOLEAN;
    
    WHILE v_year <= 2025 DO
        SET v_month = 1;
        WHILE v_month <= 12 DO
            SET v_date_sk = v_year * 100 + v_month;
            SET v_decade = CONCAT(FLOOR(v_year/10)*10, 's');
            SET v_leap = (v_year % 4 = 0 AND (v_year % 100 != 0 OR v_year % 400 = 0));
            
            INSERT IGNORE INTO dim_date (date_sk, record_year, record_month, record_year_month, decade, is_leap_year)
            VALUES (v_date_sk, v_year, v_month, CONCAT(v_year, '-', LPAD(v_month, 2, '0')), v_decade, v_leap);
            
            SET v_month = v_month + 1;
        END WHILE;
        SET v_year = v_year + 1;
    END WHILE;
END //
DELIMITER ;

CALL sp_generate_dates();
DROP PROCEDURE IF EXISTS sp_generate_dates;

-- =====================================================
-- EMISIONES CO2 - INSERTs DIRECTOS
-- =====================================================

-- China
INSERT INTO fact_co2_emissions (country_sk, date_sk, co2_emissions_mt, co2_per_capita_t, population_millions, gdp_billions)
SELECT c.country_sk, d.date_sk, e.co2_mt, e.co2_pc, e.pop, e.gdp
FROM dim_country c
CROSS JOIN dim_date d
INNER JOIN (
    SELECT 2000 as yr, 3536 as co2_mt, 2.8 as co2_pc, 1265 as pop, 1211 as gdp UNION ALL
    SELECT 2005, 6030, 4.6, 1304, 2286 UNION ALL
    SELECT 2010, 9024, 6.7, 1341, 6105 UNION ALL
    SELECT 2015, 10124, 7.4, 1371, 11065 UNION ALL
    SELECT 2020, 10895, 7.8, 1411, 14343 UNION ALL
    SELECT 2024, 11971, 8.4, 1425, 17963
) e ON d.record_year = e.yr AND d.record_month = 1
WHERE c.iso_code = 'CHN';

-- USA
INSERT INTO fact_co2_emissions (country_sk, date_sk, co2_emissions_mt, co2_per_capita_t, population_millions, gdp_billions)
SELECT c.country_sk, d.date_sk, e.co2_mt, e.co2_pc, e.pop, e.gdp
FROM dim_country c
CROSS JOIN dim_date d
INNER JOIN (
    SELECT 2000 as yr, 5851 as co2_mt, 20.6 as co2_pc, 282 as pop, 10252 as gdp UNION ALL
    SELECT 2005, 5994, 20.1, 295, 13094 UNION ALL
    SELECT 2010, 5700, 18.3, 310, 15049 UNION ALL
    SELECT 2015, 5245, 16.3, 320, 18219 UNION ALL
    SELECT 2020, 4718, 14.3, 331, 21095 UNION ALL
    SELECT 2024, 4922, 14.5, 336, 25462
) e ON d.record_year = e.yr AND d.record_month = 1
WHERE c.iso_code = 'USA';

-- India
INSERT INTO fact_co2_emissions (country_sk, date_sk, co2_emissions_mt, co2_per_capita_t, population_millions, gdp_billions)
SELECT c.country_sk, d.date_sk, e.co2_mt, e.co2_pc, e.pop, e.gdp
FROM dim_country c
CROSS JOIN dim_date d
INNER JOIN (
    SELECT 2000 as yr, 987 as co2_mt, 1.0 as co2_pc, 1053 as pop, 468 as gdp UNION ALL
    SELECT 2005, 1338, 1.2, 1141, 834 UNION ALL
    SELECT 2010, 2034, 1.7, 1234, 1676 UNION ALL
    SELECT 2015, 2457, 1.9, 1310, 2103 UNION ALL
    SELECT 2020, 2442, 1.8, 1380, 2671 UNION ALL
    SELECT 2024, 2936, 2.0, 1440, 3385
) e ON d.record_year = e.yr AND d.record_month = 1
WHERE c.iso_code = 'IND';

-- Germany
INSERT INTO fact_co2_emissions (country_sk, date_sk, co2_emissions_mt, co2_per_capita_t, population_millions, gdp_billions)
SELECT c.country_sk, d.date_sk, e.co2_mt, e.co2_pc, e.pop, e.gdp
FROM dim_country c
CROSS JOIN dim_date d
INNER JOIN (
    SELECT 2000 as yr, 850 as co2_mt, 10.3 as co2_pc, 82 as pop, 1900 as gdp UNION ALL
    SELECT 2005, 810, 9.8, 82, 2780 UNION ALL
    SELECT 2010, 770, 9.4, 81, 3417 UNION ALL
    SELECT 2015, 720, 8.8, 82, 3357 UNION ALL
    SELECT 2020, 620, 7.5, 83, 3880 UNION ALL
    SELECT 2024, 580, 6.9, 84, 4467
) e ON d.record_year = e.yr AND d.record_month = 1
WHERE c.iso_code = 'DEU';

-- UK
INSERT INTO fact_co2_emissions (country_sk, date_sk, co2_emissions_mt, co2_per_capita_t, population_millions, gdp_billions)
SELECT c.country_sk, d.date_sk, e.co2_mt, e.co2_pc, e.pop, e.gdp
FROM dim_country c
CROSS JOIN dim_date d
INNER JOIN (
    SELECT 2000 as yr, 605 as co2_mt, 10.2 as co2_pc, 59 as pop, 1657 as gdp UNION ALL
    SELECT 2005, 595, 10.0, 60, 2538 UNION ALL
    SELECT 2010, 545, 8.7, 63, 2409 UNION ALL
    SELECT 2015, 435, 6.7, 65, 2928 UNION ALL
    SELECT 2020, 340, 5.1, 67, 2761 UNION ALL
    SELECT 2024, 305, 4.5, 68, 3070
) e ON d.record_year = e.yr AND d.record_month = 1
WHERE c.iso_code = 'GBR';

-- France
INSERT INTO fact_co2_emissions (country_sk, date_sk, co2_emissions_mt, co2_per_capita_t, population_millions, gdp_billions)
SELECT c.country_sk, d.date_sk, e.co2_mt, e.co2_pc, e.pop, e.gdp
FROM dim_country c
CROSS JOIN dim_date d
INNER JOIN (
    SELECT 2000 as yr, 415 as co2_mt, 6.8 as co2_pc, 61 as pop, 1366 as gdp UNION ALL
    SELECT 2005, 410, 6.6, 63, 2213 UNION ALL
    SELECT 2010, 375, 5.9, 65, 2647 UNION ALL
    SELECT 2015, 350, 5.3, 66, 2439 UNION ALL
    SELECT 2020, 290, 4.4, 67, 2631 UNION ALL
    SELECT 2024, 280, 4.1, 68, 2921
) e ON d.record_year = e.yr AND d.record_month = 1
WHERE c.iso_code = 'FRA';

-- Japan
INSERT INTO fact_co2_emissions (country_sk, date_sk, co2_emissions_mt, co2_per_capita_t, population_millions, gdp_billions)
SELECT c.country_sk, d.date_sk, e.co2_mt, e.co2_pc, e.pop, e.gdp
FROM dim_country c
CROSS JOIN dim_date d
INNER JOIN (
    SELECT 2000 as yr, 1223 as co2_mt, 9.7 as co2_pc, 126 as pop, 4882 as gdp UNION ALL
    SELECT 2005, 1250, 9.8, 127, 4655 UNION ALL
    SELECT 2010, 1175, 9.2, 128, 5759 UNION ALL
    SELECT 2015, 1200, 9.4, 127, 4389 UNION ALL
    SELECT 2020, 1035, 8.2, 126, 4951 UNION ALL
    SELECT 2024, 972, 7.8, 125, 4230
) e ON d.record_year = e.yr AND d.record_month = 1
WHERE c.iso_code = 'JPN';

-- Russia
INSERT INTO fact_co2_emissions (country_sk, date_sk, co2_emissions_mt, co2_per_capita_t, population_millions, gdp_billions)
SELECT c.country_sk, d.date_sk, e.co2_mt, e.co2_pc, e.pop, e.gdp
FROM dim_country c
CROSS JOIN dim_date d
INNER JOIN (
    SELECT 2000 as yr, 1541 as co2_mt, 10.5 as co2_pc, 146 as pop, 278 as gdp UNION ALL
    SELECT 2005, 1560, 10.8, 143, 764 UNION ALL
    SELECT 2010, 1650, 11.6, 143, 1528 UNION ALL
    SELECT 2015, 1680, 11.6, 144, 1364 UNION ALL
    SELECT 2020, 1570, 10.8, 145, 1483 UNION ALL
    SELECT 2024, 1809, 12.4, 146, 1923
) e ON d.record_year = e.yr AND d.record_month = 1
WHERE c.iso_code = 'RUS';

-- Brazil
INSERT INTO fact_co2_emissions (country_sk, date_sk, co2_emissions_mt, co2_per_capita_t, population_millions, gdp_billions)
SELECT c.country_sk, d.date_sk, e.co2_mt, e.co2_pc, e.pop, e.gdp
FROM dim_country c
CROSS JOIN dim_date d
INNER JOIN (
    SELECT 2000 as yr, 320 as co2_mt, 1.9 as co2_pc, 174 as pop, 655 as gdp UNION ALL
    SELECT 2005, 380, 2.1, 186, 892 UNION ALL
    SELECT 2010, 460, 2.4, 195, 2209 UNION ALL
    SELECT 2015, 490, 2.4, 204, 1802 UNION ALL
    SELECT 2020, 440, 2.1, 212, 1447 UNION ALL
    SELECT 2024, 480, 2.2, 215, 1920
) e ON d.record_year = e.yr AND d.record_month = 1
WHERE c.iso_code = 'BRA';

-- Indonesia
INSERT INTO fact_co2_emissions (country_sk, date_sk, co2_emissions_mt, co2_per_capita_t, population_millions, gdp_billions)
SELECT c.country_sk, d.date_sk, e.co2_mt, e.co2_pc, e.pop, e.gdp
FROM dim_country c
CROSS JOIN dim_date d
INNER JOIN (
    SELECT 2000 as yr, 287 as co2_mt, 1.4 as co2_pc, 211 as pop, 300 as gdp UNION ALL
    SELECT 2005, 360, 1.6, 228, 486 UNION ALL
    SELECT 2010, 480, 2.0, 240, 755 UNION ALL
    SELECT 2015, 560, 2.2, 258, 861 UNION ALL
    SELECT 2020, 620, 2.3, 274, 1059 UNION ALL
    SELECT 2024, 722, 2.5, 280, 1310
) e ON d.record_year = e.yr AND d.record_month = 1
WHERE c.iso_code = 'IDN';

-- =====================================================
-- MEZCLA ENERGÉTICA
-- =====================================================

-- China
INSERT INTO fact_energy_mix (country_sk, date_sk, coal_pct, gas_pct, nuclear_pct, solar_pct, wind_pct, hydro_pct, renewables_total_pct, fossil_total_pct)
SELECT c.country_sk, d.date_sk, e.coal, e.gas, e.nuclear, e.solar, e.wind, e.hydro, e.renew, e.fossil
FROM dim_country c
CROSS JOIN dim_date d
INNER JOIN (
    SELECT 2000 as yr, 50 as coal, 10 as gas, 2 as nuclear, 0 as solar, 0 as wind, 18 as hydro, 0 as renew, 60 as fossil UNION ALL
    SELECT 2005, 55, 12, 2, 0, 0, 18, 0, 67 UNION ALL
    SELECT 2010, 58, 13, 3, 0, 1, 18, 1, 71 UNION ALL
    SELECT 2015, 60, 12, 3, 2, 3, 18, 5, 72 UNION ALL
    SELECT 2020, 55, 10, 5, 4, 5, 18, 9, 65 UNION ALL
    SELECT 2024, 45, 10, 5, 6, 5, 18, 11, 55
) e ON d.record_year = e.yr AND d.record_month = 1
WHERE c.iso_code = 'CHN';

-- USA
INSERT INTO fact_energy_mix (country_sk, date_sk, coal_pct, gas_pct, nuclear_pct, solar_pct, wind_pct, hydro_pct, renewables_total_pct, fossil_total_pct)
SELECT c.country_sk, d.date_sk, e.coal, e.gas, e.nuclear, e.solar, e.wind, e.hydro, e.renew, e.fossil
FROM dim_country c
CROSS JOIN dim_date d
INNER JOIN (
    SELECT 2000 as yr, 33 as coal, 22 as gas, 8 as nuclear, 0 as solar, 0 as wind, 6 as hydro, 0 as renew, 55 as fossil UNION ALL
    SELECT 2005, 32, 23, 8, 0, 0, 6, 0, 55 UNION ALL
    SELECT 2010, 30, 25, 9, 0, 1, 6, 1, 55 UNION ALL
    SELECT 2015, 28, 27, 9, 1, 2, 6, 3, 55 UNION ALL
    SELECT 2020, 24, 28, 8, 1, 3, 6, 4, 52 UNION ALL
    SELECT 2024, 22, 27, 8, 2, 4, 6, 6, 49
) e ON d.record_year = e.yr AND d.record_month = 1
WHERE c.iso_code = 'USA';

-- Germany
INSERT INTO fact_energy_mix (country_sk, date_sk, coal_pct, gas_pct, nuclear_pct, solar_pct, wind_pct, hydro_pct, renewables_total_pct, fossil_total_pct)
SELECT c.country_sk, d.date_sk, e.coal, e.gas, e.nuclear, e.solar, e.wind, e.hydro, e.renew, e.fossil
FROM dim_country c
CROSS JOIN dim_date d
INNER JOIN (
    SELECT 2000 as yr, 26 as coal, 20 as gas, 12 as nuclear, 0 as solar, 1 as wind, 2 as hydro, 1 as renew, 46 as fossil UNION ALL
    SELECT 2005, 25, 21, 12, 0, 2, 2, 2, 46 UNION ALL
    SELECT 2010, 23, 22, 11, 1, 5, 2, 6, 45 UNION ALL
    SELECT 2015, 25, 20, 8, 2, 8, 2, 10, 45 UNION ALL
    SELECT 2020, 18, 22, 6, 3, 11, 2, 14, 40 UNION ALL
    SELECT 2024, 12, 20, 5, 5, 14, 2, 19, 32
) e ON d.record_year = e.yr AND d.record_month = 1
WHERE c.iso_code = 'DEU';

-- UK
INSERT INTO fact_energy_mix (country_sk, date_sk, coal_pct, gas_pct, nuclear_pct, solar_pct, wind_pct, hydro_pct, renewables_total_pct, fossil_total_pct)
SELECT c.country_sk, d.date_sk, e.coal, e.gas, e.nuclear, e.solar, e.wind, e.hydro, e.renew, e.fossil
FROM dim_country c
CROSS JOIN dim_date d
INNER JOIN (
    SELECT 2000 as yr, 16 as coal, 30 as gas, 9 as nuclear, 0 as solar, 0 as wind, 2 as hydro, 0 as renew, 46 as fossil UNION ALL
    SELECT 2005, 15, 32, 9, 0, 1, 2, 1, 47 UNION ALL
    SELECT 2010, 12, 34, 8, 0, 2, 2, 2, 46 UNION ALL
    SELECT 2015, 8, 30, 8, 1, 5, 2, 6, 38 UNION ALL
    SELECT 2020, 3, 32, 6, 2, 8, 2, 10, 35 UNION ALL
    SELECT 2024, 1, 30, 5, 3, 10, 2, 13, 31
) e ON d.record_year = e.yr AND d.record_month = 1
WHERE c.iso_code = 'GBR';

-- France
INSERT INTO fact_energy_mix (country_sk, date_sk, coal_pct, gas_pct, nuclear_pct, solar_pct, wind_pct, hydro_pct, renewables_total_pct, fossil_total_pct)
SELECT c.country_sk, d.date_sk, e.coal, e.gas, e.nuclear, e.solar, e.wind, e.hydro, e.renew, e.fossil
FROM dim_country c
CROSS JOIN dim_date d
INNER JOIN (
    SELECT 2000 as yr, 5 as coal, 10 as gas, 40 as nuclear, 0 as solar, 0 as wind, 13 as hydro, 0 as renew, 15 as fossil UNION ALL
    SELECT 2005, 4, 10, 42, 0, 0, 13, 0, 14 UNION ALL
    SELECT 2010, 3, 10, 42, 0, 1, 13, 1, 13 UNION ALL
    SELECT 2015, 2, 10, 40, 1, 2, 13, 3, 12 UNION ALL
    SELECT 2020, 1, 10, 37, 2, 3, 13, 5, 11 UNION ALL
    SELECT 2024, 1, 10, 36, 3, 4, 13, 7, 11
) e ON d.record_year = e.yr AND d.record_month = 1
WHERE c.iso_code = 'FRA';

-- Denmark
INSERT INTO fact_energy_mix (country_sk, date_sk, coal_pct, gas_pct, nuclear_pct, solar_pct, wind_pct, hydro_pct, renewables_total_pct, fossil_total_pct)
SELECT c.country_sk, d.date_sk, e.coal, e.gas, e.nuclear, e.solar, e.wind, e.hydro, e.renew, e.fossil
FROM dim_country c
CROSS JOIN dim_date d
INNER JOIN (
    SELECT 2000 as yr, 15 as coal, 15 as gas, 0 as nuclear, 0 as solar, 2 as wind, 1 as hydro, 2 as renew, 30 as fossil UNION ALL
    SELECT 2005, 12, 18, 0, 0, 5, 1, 5, 30 UNION ALL
    SELECT 2010, 10, 18, 0, 1, 8, 1, 9, 28 UNION ALL
    SELECT 2015, 8, 15, 0, 2, 12, 1, 14, 23 UNION ALL
    SELECT 2020, 4, 12, 0, 4, 15, 1, 19, 16 UNION ALL
    SELECT 2024, 2, 10, 0, 6, 18, 1, 24, 12
) e ON d.record_year = e.yr AND d.record_month = 1
WHERE c.iso_code = 'DNK';

-- Brazil
INSERT INTO fact_energy_mix (country_sk, date_sk, coal_pct, gas_pct, nuclear_pct, solar_pct, wind_pct, hydro_pct, renewables_total_pct, fossil_total_pct)
SELECT c.country_sk, d.date_sk, e.coal, e.gas, e.nuclear, e.solar, e.wind, e.hydro, e.renew, e.fossil
FROM dim_country c
CROSS JOIN dim_date d
INNER JOIN (
    SELECT 2000 as yr, 3 as coal, 5 as gas, 2 as nuclear, 0 as solar, 0 as wind, 40 as hydro, 0 as renew, 8 as fossil UNION ALL
    SELECT 2005, 3, 6, 2, 0, 0, 42, 0, 9 UNION ALL
    SELECT 2010, 3, 7, 3, 0, 0, 43, 0, 10 UNION ALL
    SELECT 2015, 4, 8, 3, 0, 1, 42, 1, 12 UNION ALL
    SELECT 2020, 4, 9, 3, 1, 2, 40, 3, 13 UNION ALL
    SELECT 2024, 4, 10, 3, 2, 3, 38, 5, 14
) e ON d.record_year = e.yr AND d.record_month = 1
WHERE c.iso_code = 'BRA';

-- India
INSERT INTO fact_energy_mix (country_sk, date_sk, coal_pct, gas_pct, nuclear_pct, solar_pct, wind_pct, hydro_pct, renewables_total_pct, fossil_total_pct)
SELECT c.country_sk, d.date_sk, e.coal, e.gas, e.nuclear, e.solar, e.wind, e.hydro, e.renew, e.fossil
FROM dim_country c
CROSS JOIN dim_date d
INNER JOIN (
    SELECT 2000 as yr, 22 as coal, 7 as gas, 1 as nuclear, 0 as solar, 0 as wind, 4 as hydro, 0 as renew, 29 as fossil UNION ALL
    SELECT 2005, 24, 8, 2, 0, 0, 4, 0, 32 UNION ALL
    SELECT 2010, 28, 9, 2, 0, 0, 4, 0, 37 UNION ALL
    SELECT 2015, 30, 10, 2, 1, 1, 4, 2, 40 UNION ALL
    SELECT 2020, 28, 12, 3, 2, 2, 4, 4, 40 UNION ALL
    SELECT 2024, 26, 13, 3, 3, 3, 4, 6, 39
) e ON d.record_year = e.yr AND d.record_month = 1
WHERE c.iso_code = 'IND';

-- =====================================================
-- TEMPERATURA ANOMALÍA
-- =====================================================

INSERT INTO fact_temperature_anomaly (region_sk, date_sk, temp_anomaly_c, co2_ppm)
SELECT r.region_sk, d.date_sk, e.temp_anom, e.co2_ppm
FROM dim_region r
CROSS JOIN dim_date d
INNER JOIN (
    SELECT 'Global' as region, 2000 as yr, 1 as mnth, 0.42 as temp_anom, 369 as co2_ppm UNION ALL
    SELECT 'Global', 2005, 1, 0.63, 379 UNION ALL
    SELECT 'Global', 2010, 1, 0.68, 389 UNION ALL
    SELECT 'Global', 2015, 1, 0.89, 400 UNION ALL
    SELECT 'Global', 2020, 1, 0.95, 413 UNION ALL
    SELECT 'Global', 2024, 1, 1.31, 422 UNION ALL
    SELECT 'Global', 2025, 1, 1.25, 425 UNION ALL
    SELECT 'Arctic', 2000, 1, 1.5, 369 UNION ALL
    SELECT 'Arctic', 2005, 1, 2.0, 379 UNION ALL
    SELECT 'Arctic', 2010, 1, 2.2, 389 UNION ALL
    SELECT 'Arctic', 2015, 1, 3.0, 400 UNION ALL
    SELECT 'Arctic', 2020, 1, 3.5, 413 UNION ALL
    SELECT 'Arctic', 2024, 1, 4.4, 422 UNION ALL
    SELECT 'Europe', 2000, 1, 0.5, 369 UNION ALL
    SELECT 'Europe', 2005, 1, 0.75, 379 UNION ALL
    SELECT 'Europe', 2010, 1, 0.8, 389 UNION ALL
    SELECT 'Europe', 2015, 1, 1.0, 400 UNION ALL
    SELECT 'Europe', 2020, 1, 1.1, 413 UNION ALL
    SELECT 'Europe', 2024, 1, 1.5, 422 UNION ALL
    SELECT 'North_America', 2000, 1, 0.45, 369 UNION ALL
    SELECT 'North_America', 2005, 1, 0.6, 379 UNION ALL
    SELECT 'North_America', 2010, 1, 0.65, 389 UNION ALL
    SELECT 'North_America', 2015, 1, 0.85, 400 UNION ALL
    SELECT 'North_America', 2020, 1, 0.9, 413 UNION ALL
    SELECT 'North_America', 2024, 1, 1.25, 422 UNION ALL
    SELECT 'Asia', 2000, 1, 0.4, 369 UNION ALL
    SELECT 'Asia', 2005, 1, 0.6, 379 UNION ALL
    SELECT 'Asia', 2010, 1, 0.7, 389 UNION ALL
    SELECT 'Asia', 2015, 1, 0.9, 400 UNION ALL
    SELECT 'Asia', 2020, 1, 0.95, 413 UNION ALL
    SELECT 'Asia', 2024, 1, 1.3, 422
) e ON r.region_name = e.region AND d.record_year = e.yr AND d.record_month = e.mnth;

-- =====================================================
-- PRECIOS DE CARBONO
-- =====================================================

INSERT INTO fact_carbon_prices (market_sk, date_sk, price)
SELECT m.market_sk, d.date_sk, e.price
FROM dim_carbon_market m
CROSS JOIN dim_date d
INNER JOIN (
    SELECT 'EU_ETS' as market, 2005 as yr, 1 as mnth, 15.2 as price UNION ALL
    SELECT 'EU_ETS', 2007, 1, 0.05 UNION ALL
    SELECT 'EU_ETS', 2010, 1, 11.8 UNION ALL
    SELECT 'EU_ETS', 2015, 1, 6.0 UNION ALL
    SELECT 'EU_ETS', 2018, 1, 16.2 UNION ALL
    SELECT 'EU_ETS', 2020, 1, 22.4 UNION ALL
    SELECT 'EU_ETS', 2021, 1, 55.6 UNION ALL
    SELECT 'EU_ETS', 2022, 1, 87.1 UNION ALL
    SELECT 'EU_ETS', 2023, 1, 91.4 UNION ALL
    SELECT 'EU_ETS', 2024, 1, 73.0 UNION ALL
    SELECT 'EU_ETS', 2025, 1, 75.6 UNION ALL
    SELECT 'California', 2013, 1, 12.0 UNION ALL
    SELECT 'California', 2015, 1, 14.0 UNION ALL
    SELECT 'California', 2020, 1, 18.0 UNION ALL
    SELECT 'California', 2022, 1, 30.0 UNION ALL
    SELECT 'California', 2024, 1, 32.31 UNION ALL
    SELECT 'UK_ETS', 2021, 1, 50.0 UNION ALL
    SELECT 'UK_ETS', 2023, 1, 78.0 UNION ALL
    SELECT 'UK_ETS', 2024, 1, 48.70 UNION ALL
    SELECT 'RGGI', 2009, 1, 4.0 UNION ALL
    SELECT 'RGGI', 2015, 1, 8.0 UNION ALL
    SELECT 'RGGI', 2020, 1, 13.0 UNION ALL
    SELECT 'RGGI', 2024, 1, 19.97 UNION ALL
    SELECT 'China_ETS', 2021, 1, 48.0 UNION ALL
    SELECT 'China_ETS', 2023, 1, 75.0 UNION ALL
    SELECT 'China_ETS', 2024, 1, 116.23
) e ON m.market_name = e.market AND d.record_year = e.yr AND d.record_month = e.mnth;

-- =====================================================
-- EVENTOS CLIMÁTICOS
-- =====================================================

INSERT INTO fact_climate_events (event_type_sk, date_sk, description, region, severity_score, economic_impact_billions)
SELECT et.event_type_sk, d.date_sk, e.descr, e.reg, e.sev, e.impact
FROM dim_event_type et
CROSS JOIN dim_date d
INNER JOIN (
    SELECT 'tsunami' as type, 2004 as yr, 12 as mnth, 'Indian Ocean tsunami (227,000 deaths)' as descr, 'Asia' as reg, 9 as sev, 0 as impact UNION ALL
    SELECT 'hurricane', 2005, 8, 'Hurricane Katrina (~1,800 deaths, $125B)', 'USA', 9, 125 UNION ALL
    SELECT 'policy', 2015, 12, 'Paris Agreement signed (COP21)', 'global', 10, 0 UNION ALL
    SELECT 'temperature', 2023, 7, 'Hottest month in recorded history', 'global', 9, 0 UNION ALL
    SELECT 'heatwave', 2022, 7, 'European heatwave', 'Europe', 8, 30 UNION ALL
    SELECT 'flood', 2022, 9, 'Pakistan floods (1,700 deaths, $30B)', 'Pakistan', 9, 30 UNION ALL
    SELECT 'earthquake', 2023, 2, 'Turkey-Syria earthquake (50,000+ deaths)', 'Turkey', 9, 100 UNION ALL
    SELECT 'policy', 2023, 12, 'COP28: transitioning away from fossil fuels', 'global', 9, 0 UNION ALL
    SELECT 'wildfire', 2025, 1, 'Los Angeles wildfires ($250B+ damage)', 'USA', 9, 250 UNION ALL
    SELECT 'temperature', 2024, 7, 'Hottest day ever recorded (17.16C)', 'global', 9, 0 UNION ALL
    SELECT 'heatwave', 2024, 6, 'European heatwave', 'Europe', 7, 20 UNION ALL
    SELECT 'flood', 2024, 5, 'Brazil floods', 'Brazil', 7, 15 UNION ALL
    SELECT 'wildfire', 2023, 8, 'Canada wildfires', 'North America', 8, 50 UNION ALL
    SELECT 'policy', 2021, 11, 'COP26 Glasgow', 'global', 8, 0 UNION ALL
    SELECT 'hurricane', 2017, 9, 'Hurricane Harvey, Irma, Maria', 'USA', 9, 200 UNION ALL
    SELECT 'drought', 2010, 7, 'Russia heatwave and drought', 'Europe', 8, 15
) e ON et.event_type_name = e.type AND d.record_year = e.yr AND d.record_month = e.mnth;

-- =====================================================
-- VERIFICACIÓN
-- =====================================================
SELECT 'dim_country' as table_name, COUNT(*) as row_count FROM dim_country
UNION ALL SELECT 'dim_date', COUNT(*) FROM dim_date
UNION ALL SELECT 'dim_region', COUNT(*) FROM dim_region
UNION ALL SELECT 'dim_carbon_market', COUNT(*) FROM dim_carbon_market
UNION ALL SELECT 'dim_event_type', COUNT(*) FROM dim_event_type
UNION ALL SELECT 'fact_co2_emissions', COUNT(*) FROM fact_co2_emissions
UNION ALL SELECT 'fact_energy_mix', COUNT(*) FROM fact_energy_mix
UNION ALL SELECT 'fact_temperature_anomaly', COUNT(*) FROM fact_temperature_anomaly
UNION ALL SELECT 'fact_carbon_prices', COUNT(*) FROM fact_carbon_prices
UNION ALL SELECT 'fact_climate_events', COUNT(*) FROM fact_climate_events;