# Global Climate Pipeline - Agent Instructions

## Project Overview
Python/Streamlit dashboard for global climate and energy data analysis. Data flows from source files → staging → DWH → dashboard visualization.

## Database
- **Engine**: MySQL (climate_dwh)
- **Credentials**: DB_USER=root, DB_PASSWORD=kev12345, DB_HOST=localhost, DB_PORT=3306
- **Connection string**: `mysql+pymysql://root:kev12345@localhost:3306/climate_dwh`

## Key Commands

### Dashboard
```bash
streamlit run dashboard/app.py
```
Runs on http://localhost:8503

### Tests
```bash
pytest                    # All tests
pytest tests/test_dashboard_queries.py  # Specific file
```
**Note**: Tests require database to be populated with seed data. Many tests will fail if tables are empty.

### Database Setup Order
1. `sql/04_create_climate_tables.sql` - Creates schema (tables, views)
2. `sql/05_seed_climate_data.sql` - Populates data

**Important**: To drop tables with FK constraints, use:
```sql
SET FOREIGN_KEY_CHECKS = 0;
DROP TABLE IF EXISTS ...;
SET FOREIGN_KEY_CHECKS = 1;
```
Delete order: fact tables → views → dimension tables.

## Architecture

### Data Flow (ETL Pipeline)
```
Source Files → Staging → DWH → Dashboard
```

### Architecture Layers

| Layer | Files | Description |
|-------|-------|-------------|
| **Audit** | `sql/01_create_audit_tables.sql` | `etl_execution_log` for pipeline tracking |
| **Staging** | `sql/02_create_staging_tables.sql` | `stg_co2_emissions`, `stg_energy_mix` |
| **DWH** | `sql/04_create_climate_tables.sql` | 5 dimensions + 5 fact tables + 5 views |
| **Seed** | `sql/05_seed_climate_data.sql` | Stored procedure `sp_generate_dates()` |

### Data Model (Star Schema)

**Dimensions:**
- `dim_country` - Countries (30 records)
- `dim_date` - Time (312 records: 2000-2025 × 12 months)
- `dim_region` - Regions (8): Global, Arctic, Europe, North_America, Asia, Tropics, etc.
- `dim_carbon_market` - Carbon markets (5): EU_ETS, California, RGGI, UK_ETS, China_ETS
- `dim_event_type` - Event types (9): policy, hurricane, wildfire, flood, heatwave, etc.

**Fact Tables:**
- `fact_co2_emissions` - CO2 emissions by country/year
- `fact_energy_mix` - Energy mix (renewables, fossil, nuclear, solar, wind)
- `fact_temperature_anomaly` - Temperature anomalies by region
- `fact_carbon_prices` - Carbon market prices
- `fact_climate_events` - Extreme climate events

### Dashboard Tabs
1. Emisiones Globales - CO2 trends
2. Principales Emisores - Top 15 countries
3. Transición Energética - Energy mix (renewables, fossil, nuclear, solar, wind)
4. Temperatura - Temperature anomalies by region
5. Eventos y Carbono - Climate events and carbon market prices

### Filters (Sidebar)
- **Rango de Años**: Slider for time period selection
- **Modo de Vista**: General (all countries) or specific countries selection
- **Selección de Países**: Multiselect when "Analizar países específicos" is chosen

### Tech Stack
- **DB**: MySQL + SQLAlchemy
- **Transform**: SQL Procedures + Direct INSERTs
- **Viz**: Streamlit + Plotly
- **Testing**: Pytest

## Known Quirks

1. **SQL Mode**: MySQL uses `ONLY_FULL_GROUP_BY` - all non-aggregated SELECT columns must be in GROUP BY
2. **Chart color argument**: `px.bar()` requires DataFrame as first argument, not separate arrays. Always use: `px.bar(df, x='col', y='col')`
3. **Currency column**: Located in `dim_carbon_market`, not in `fact_carbon_prices` (correct query uses `m.currency`)
4. **Austria ISO code**: Stored as 'AUT' (not 'AUS' which is Australia)
5. **Streamlit caching**: Use `@st.cache_data(ttl=300)` for database queries to avoid repeated hits

## Areas of Improvement (Best Practices)

1. **No Alembic**: Migrations are manual SQL scripts. Consider adding Alembic for schema versioning
2. **No Orchestration**: No Airflow/Prefect - scripts run manually in order
3. **Foreign Keys**: Consider using `NOT VALID` for large table FK additions
4. **Index Strategy**: For high-volume inserts, consider composite indexes on (country_sk, date_sk)

## Project Structure
```
├── dashboard/app.py          # Streamlit dashboard
├── sql/                      # Database scripts
│   ├── 01_create_audit_tables.sql
│   ├── 02_create_staging_tables.sql
│   ├── 03_create_dwh_tables.sql
│   ├── 04_create_climate_tables.sql  # Main schema
│   └── 05_seed_climate_data.sql      # Seed data
├── tests/                    # Pytest test suite
│   ├── conftest.py           # Fixtures
│   ├── test_database.py       # Schema tests
│   ├── test_data_validation.py
│   └── test_dashboard_queries.py
├── config/                   # Configuration
│   └── database.py           # SQLAlchemy engine config
├── data/                     # Source data files
├── docs/                     # Documentation
└── logs/                     # Log files
```

## Requirements
```
pandas
SQLAlchemy
PyMySQL
streamlit
plotly
python-dotenv
pytest
```