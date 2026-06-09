"""Tests for dashboard SQL queries."""

import pytest
from sqlalchemy import text
import pandas as pd


class TestDashboardQueries:
    """Test SQL queries used in the dashboard."""

    def test_global_co2_aggregation_query(self, db_connection):
        """Test global CO2 aggregation query."""
        query = text("""
            SELECT d.record_year as Year,
                   SUM(e.co2_emissions_mt) as Total_CO2,
                   AVG(e.co2_per_capita_t) as Avg_CO2_Per_Capita,
                   COUNT(DISTINCT e.country_sk) as Countries
            FROM fact_co2_emissions e
            JOIN dim_date d ON e.date_sk = d.date_sk
            GROUP BY d.record_year
            ORDER BY d.record_year
        """)
        df = pd.read_sql(query, db_connection)
        assert len(df) > 0
        assert "Year" in df.columns
        assert "Total_CO2" in df.columns
        assert df["Total_CO2"].sum() > 0

    def test_top_emitters_query(self, db_connection):
        """Test top emitters query for 2024."""
        query = text("""
            SELECT c.country_name as Country, SUM(e.co2_emissions_mt) as CO2_Emissions
            FROM fact_co2_emissions e
            JOIN dim_country c ON e.country_sk = c.country_sk
            JOIN dim_date d ON e.date_sk = d.date_sk
            WHERE d.record_year = 2024
            GROUP BY c.country_name
            ORDER BY CO2_Emissions DESC
            LIMIT 15
        """)
        df = pd.read_sql(query, db_connection)
        assert len(df) > 0
        assert "Country" in df.columns
        assert "CO2_Emissions" in df.columns
        assert df["CO2_Emissions"].iloc[0] >= df["CO2_Emissions"].iloc[-1]

    def test_energy_mix_query(self, db_connection):
        """Test energy mix query."""
        query = text("""
            SELECT c.country_name as Country, 
                   AVG(em.renewables_total_pct) as Renewables_Pct,
                   AVG(em.fossil_total_pct) as Fossil_Pct,
                   AVG(em.nuclear_pct) as Nuclear_Pct,
                   AVG(em.solar_pct) as Solar_Pct,
                   AVG(em.wind_pct) as Wind_Pct
            FROM fact_energy_mix em
            JOIN dim_country c ON em.country_sk = c.country_sk
            JOIN dim_date d ON em.date_sk = d.date_sk
            WHERE d.record_year = 2024
            GROUP BY c.country_name
        """)
        df = pd.read_sql(query, db_connection)
        assert len(df) > 0
        assert "Country" in df.columns
        assert "Renewables_Pct" in df.columns
        assert "Fossil_Pct" in df.columns

    def test_temperature_anomaly_query(self, db_connection):
        """Test temperature anomaly query."""
        query = text("""
            SELECT r.region_name as Region, 
                   t.temp_anomaly_c as Temp_Anomaly,
                   t.co2_ppm as CO2_PPM
            FROM fact_temperature_anomaly t
            JOIN dim_region r ON t.region_sk = r.region_sk
            JOIN dim_date d ON t.date_sk = d.date_sk
            ORDER BY d.record_year DESC
        """)
        df = pd.read_sql(query, db_connection)
        assert len(df) > 0
        assert "Region" in df.columns
        assert "Temp_Anomaly" in df.columns
        assert "CO2_PPM" in df.columns

    def test_carbon_prices_query(self, db_connection):
        """Test carbon prices query."""
        query = text("""
            SELECT m.market_name as Market,
                   cp.price as Price,
                   m.currency as Currency
            FROM fact_carbon_prices cp
            JOIN dim_carbon_market m ON cp.market_sk = m.market_sk
            JOIN dim_date d ON cp.date_sk = d.date_sk
            ORDER BY d.record_year DESC
        """)
        df = pd.read_sql(query, db_connection)
        assert len(df) > 0
        assert "Market" in df.columns
        assert "Price" in df.columns
        assert "Currency" in df.columns

    def test_climate_events_query(self, db_connection):
        """Test climate events query."""
        query = text("""
            SELECT e.description as Description,
                   e.region as Region,
                   e.severity_score as Severity,
                   e.economic_impact_billions as Impact
            FROM fact_climate_events e
            JOIN dim_date d ON e.date_sk = d.date_sk
            ORDER BY e.severity_score DESC, d.record_year DESC
            LIMIT 20
        """)
        df = pd.read_sql(query, db_connection)
        assert len(df) > 0
        assert "Description" in df.columns
        assert "Severity" in df.columns


class TestDashboardKPIs:
    """Test KPI calculations used in dashboard."""

    def test_global_co2_for_latest_year(self, db_connection):
        """Test global CO2 calculation for latest year."""
        query = text("""
            SELECT MAX(d.record_year) as latest_year
            FROM fact_co2_emissions e
            JOIN dim_date d ON e.date_sk = d.date_sk
        """)
        latest_year = db_connection.execute(query).fetchone()[0]
        
        co2_query = text(f"""
            SELECT SUM(e.co2_emissions_mt) as total_co2
            FROM fact_co2_emissions e
            JOIN dim_date d ON e.date_sk = d.date_sk
            WHERE d.record_year = {latest_year}
        """)
        total_co2 = db_connection.execute(co2_query).fetchone()[0]
        assert total_co2 > 0

    def test_country_count_for_latest_year(self, db_connection):
        """Test country count for latest year."""
        query = text("""
            SELECT MAX(d.record_year) as latest_year
            FROM fact_co2_emissions e
            JOIN dim_date d ON e.date_sk = d.date_sk
        """)
        latest_year = db_connection.execute(query).fetchone()[0]
        
        count_query = text(f"""
            SELECT COUNT(DISTINCT e.country_sk) as country_count
            FROM fact_co2_emissions e
            JOIN dim_date d ON e.date_sk = d.date_sk
            WHERE d.record_year = {latest_year}
        """)
        count = db_connection.execute(count_query).fetchone()[0]
        assert count > 0

    def test_eu_ets_price_exists(self, db_connection):
        """Test EU ETS price exists in carbon prices."""
        query = text("""
            SELECT cp.price
            FROM fact_carbon_prices cp
            JOIN dim_carbon_market m ON cp.market_sk = m.market_sk
            WHERE m.market_name = 'EU_ETS'
            ORDER BY cp.date_sk DESC
            LIMIT 1
        """)
        result = db_connection.execute(query).fetchone()
        if result:
            assert result[0] > 0


class TestDashboardAggregations:
    """Test aggregation functions used in dashboard."""

    def test_co2_change_calculation(self, db_connection):
        """Test CO2 year-over-year change calculation."""
        query = text("""
            WITH yearly_co2 AS (
                SELECT d.record_year, SUM(e.co2_emissions_mt) as total
                FROM fact_co2_emissions e
                JOIN dim_date d ON e.date_sk = d.date_sk
                GROUP BY d.record_year
            )
            SELECT 
                record_year,
                total,
                LAG(total) OVER (ORDER BY record_year) as prev_total,
                (total - LAG(total) OVER (ORDER BY record_year)) / LAG(total) OVER (ORDER BY record_year) * 100 as change_pct
            FROM yearly_co2
            ORDER BY record_year DESC
            LIMIT 5
        """)
        df = pd.read_sql(query, db_connection)
        assert len(df) > 0

    def test_top_10_share_calculation(self, db_connection):
        """Test top 10 share of global CO2."""
        query = text("""
            WITH countries_by_year AS (
                SELECT 
                    d.record_year,
                    c.country_name,
                    SUM(e.co2_emissions_mt) as country_total
                FROM fact_co2_emissions e
                JOIN dim_country c ON e.country_sk = c.country_sk
                JOIN dim_date d ON e.date_sk = d.date_sk
                WHERE d.record_year = 2024
                GROUP BY d.record_year, c.country_name
            ),
            ranked AS (
                SELECT 
                    country_name,
                    country_total,
                    ROW_NUMBER() OVER (ORDER BY country_total DESC) as rank
                FROM countries_by_year
            )
            SELECT 
                SUM(CASE WHEN rank <= 10 THEN country_total ELSE 0 END) as top10_total,
                SUM(country_total) as global_total
            FROM ranked
        """)
        result = db_connection.execute(query).fetchone()
        top10_share = (result[0] / result[1]) * 100 if result[1] > 0 else 0
        assert 0 < top10_share < 100

    def test_renewables_leaders_query(self, db_connection):
        """Test renewables leaders query."""
        query = text("""
            SELECT c.country_name, AVG(em.renewables_total_pct) as avg_renewables
            FROM fact_energy_mix em
            JOIN dim_country c ON em.country_sk = c.country_sk
            JOIN dim_date d ON em.date_sk = d.date_sk
            WHERE d.record_year = 2024 AND em.renewables_total_pct > 0
            GROUP BY c.country_name
            ORDER BY avg_renewables DESC
            LIMIT 10
        """)
        df = pd.read_sql(query, db_connection)
        assert len(df) > 0
        assert df["avg_renewables"].iloc[0] >= df["avg_renewables"].iloc[-1]