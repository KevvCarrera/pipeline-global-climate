# 🌊 Global Climate & Energy Intelligence Pipeline

Dashboard analítico para el monitoreo y análisis de datos climáticos y energéticos a nivel global.

## 📋 Descripción

Este proyecto implementa un pipeline de datos completo que integra información sobre:
- **Emisiones de CO2** por país y año
- **Mix energético** (renovables, fósiles, nuclear, solar, eólico)
- **Anomalías de temperatura** por región
- **Precios de mercados de carbono** (EU ETS, California, RGGI, etc.)
- **Eventos climáticos extremos**

Los datos fluyen desde archivos fuente → staging → data warehouse → dashboard de visualización.

## 🏗️ Arquitectura

```
Source Files → Staging → DWH → Dashboard
```

### Modelo de Datos (Star Schema)

**Dimensiones:**
- `dim_country` - 30 países
- `dim_date` - 312 registros (2000-2025 × 12 meses)
- `dim_region` - 8 regiones
- `dim_carbon_market` - 5 mercados de carbono
- `dim_event_type` - 9 tipos de eventos

**Tablas de HECHOS:**
- `fact_co2_emissions` - Emisiones de CO2
- `fact_energy_mix` - Mix energético
- `fact_temperature_anomaly` - Anomalías de temperatura
- `fact_carbon_prices` - Precios de carbono
- `fact_climate_events` - Eventos climáticos

## 🚀 Inicio Rápido

### Requisitos
```bash
pip install pandas SQLAlchemy PyMySQL streamlit plotly python-dotenv pytest
```

### Configuración
Crear archivo `.env` con las credenciales:
```env
DB_USER=root
DB_PASSWORD=kev12345
DB_HOST=localhost
DB_PORT=3306
DB_NAME=climate_dwh
```

### Setup de Base de Datos
```bash
# 1. Crear schema
mysql -u root -p < sql/04_create_climate_tables.sql

# 2. Poblar datos
mysql -u root -p < sql/05_seed_climate_data.sql
```

### Ejecutar Dashboard
```bash
streamlit run dashboard/app.py
```
Acceso: http://localhost:8503

## 📊 Dashboard

### Pestañas
1. **Emisiones Globales** - Tendencia de CO2 global y per cápita
2. **Principales Emisores** - Top 15 países por emisiones
3. **Transición Energética** - Análisis de mix energético
4. **Temperatura** - Anomalías por región y concentración de CO2
5. **Eventos y Carbono** - Eventos climáticos y precios de carbono

### Filtros
- **Rango de Años**: Slider para seleccionar período (2000-2025)
- **Modo de Vista**: Vista general o países específicos
- **Selección de Países**: Comparar países concretos

## 🧪 Testing

```bash
# Todos los tests
pytest

# Tests específicos
pytest tests/test_dashboard_queries.py
```

## 📁 Estructura del Proyecto

```
├── dashboard/app.py          # Dashboard Streamlit
├── sql/                      # Scripts SQL
│   ├── 04_create_climate_tables.sql  # Schema
│   └── 05_seed_climate_data.sql      # Datos
├── tests/                    # Suite de tests
├── config/database.py        # Configuración BD
└── requirements.txt          # Dependencias
```

## ⚙️ Tech Stack

| Componente | Tecnología |
|------------|------------|
| Base de Datos | MySQL + SQLAlchemy |
| Dashboard | Streamlit + Plotly |
| Transformación | SQL Procedures |
| Testing | Pytest |

## 👤 Autor

Desarrollado por **Kevin Carrera**

## 📄 Licencia

© 2026 - Todos los derechos reservados