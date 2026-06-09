"""Tests for data validation and integrity."""

import pytest
from sqlalchemy import text


class TestDimDateData:
    """Test dim_date table has correct data."""

    def test_dim_date_has_records(self, db_engine):
        """Verify dim_date has date records."""
        count = get_table_row_count(db_engine, "dim_date")
        assert count > 0, "dim_date should have records"

    def test_dim_date_spans_years(self, db_connection):
        """Verify dim_date contains multiple years."""
        result = db_connection.execute(text("""
            SELECT MIN(record_year) as min_year, MAX(record_year) as max_year
            FROM dim_date
        """))
        row = result.fetchone()
        assert row.min_year <= 2000
        assert row.max_year >= 2025

    def test_dim_date_has_all_months(self, db_connection):
        """Verify dim_date has all 12 months."""
        result = db_connection.execute(text("""
            SELECT COUNT(DISTINCT record_month) as month_count
            FROM dim_date
        """))
        assert result.fetchone()[0] == 12


class TestDimCountryData:
    """Test dim_country table has correct data."""

    def test_dim_country_has_records(self, db_engine):
        """Verify dim_country has country records."""
        count = get_table_row_count(db_engine, "dim_country")
        assert count >= 30, f"Expected at least 30 countries, got {count}"

    def test_country_names_are_valid(self, db_connection):
        """Verify country names are not empty."""
        result = db_connection.execute(text("""
            SELECT COUNT(*) as cnt FROM dim_country
            WHERE country_name IS NULL OR country_name = ''
        """))
        assert result.fetchone()[0] == 0

    def test_iso_codes_are_valid(self, db_connection):
        """Verify ISO codes are valid 3-letter codes."""
        result = db_connection.execute(text("""
            SELECT COUNT(*) as cnt FROM dim_country
            WHERE LENGTH(iso_code) != 3
        """))
        assert result.fetchone()[0] == 0

    def test_no_duplicate_iso_codes(self, db_connection):
        """Verify no duplicate ISO codes."""
        result = db_connection.execute(text("""
            SELECT iso_code, COUNT(*) as cnt
            FROM dim_country
            GROUP BY iso_code
            HAVING cnt > 1
        """))
        duplicates = result.fetchall()
        assert len(duplicates) == 0, f"Duplicate ISO codes found: {duplicates}"


class TestFactCO2Emissions:
    """Test fact_co2_emissions table data."""

    def test_fact_co2_has_records(self, db_engine):
        """Verify fact_co2_emissions has records."""
        count = get_table_row_count(db_engine, "fact_co2_emissions")
        assert count > 0, "fact_co2_emissions should have records"

    def test_co2_emissions_are_positive(self, db_connection):
        """Verify CO2 emissions are non-negative."""
        result = db_connection.execute(text("""
            SELECT COUNT(*) as cnt FROM fact_co2_emissions
            WHERE co2_emissions_mt < 0
        """))
        assert result.fetchone()[0] == 0

    def test_co2_per_capita_is_positive(self, db_connection):
        """Verify CO2 per capita is non-negative."""
        result = db_connection.execute(text("""
            SELECT COUNT(*) as cnt FROM fact_co2_emissions
            WHERE co2_per_capita_t < 0
        """))
        assert result.fetchone()[0] == 0

    def test_top_emitter_is_china_or_usa(self, db_connection):
        """Verify top emitters are China or USA."""
        result = db_connection.execute(text("""
            SELECT c.country_name, SUM(e.co2_emissions_mt) as total
            FROM fact_co2_emissions e
            JOIN dim_country c ON e.country_sk = c.country_sk
            JOIN dim_date d ON e.date_sk = d.date_sk
            WHERE d.record_year = 2024
            GROUP BY c.country_name
            ORDER BY total DESC
            LIMIT 2
        """))
        top_two = [row[0] for row in result.fetchall()]
        assert "China" in top_two or "United States" in top_two


class TestFactEnergyMix:
    """Test fact_energy_mix table data."""

    def test_fact_energy_mix_has_records(self, db_engine):
        """Verify fact_energy_mix has records."""
        count = get_table_row_count(db_engine, "fact_energy_mix")
        assert count > 0, "fact_energy_mix should have records"

    def test_renewables_percentage_is_valid(self, db_connection):
        """Verify renewables percentage is between 0 and 100."""
        result = db_connection.execute(text("""
            SELECT COUNT(*) as cnt FROM fact_energy_mix
            WHERE renewables_total_pct < 0 OR renewables_total_pct > 100
        """))
        assert result.fetchone()[0] == 0

    def test_fossil_percentage_is_valid(self, db_connection):
        """Verify fossil percentage is between 0 and 100."""
        result = db_connection.execute(text("""
            SELECT COUNT(*) as cnt FROM fact_energy_mix
            WHERE fossil_total_pct < 0 OR fossil_total_pct > 100
        """))
        assert result.fetchone()[0] == 0

    def test_solar_and_wind_are_non_negative(self, db_connection):
        """Verify solar and wind percentages are non-negative."""
        result = db_connection.execute(text("""
            SELECT COUNT(*) as cnt FROM fact_energy_mix
            WHERE solar_pct < 0 OR wind_pct < 0
        """))
        assert result.fetchone()[0] == 0


class TestFactTemperatureAnomaly:
    """Test fact_temperature_anomaly table data."""

    def test_fact_temperature_has_records(self, db_engine):
        """Verify fact_temperature_anomaly has records."""
        count = get_table_row_count(db_engine, "fact_temperature_anomaly")
        assert count > 0, "fact_temperature_anomaly should have records"

    def test_temp_anomaly_is_reasonable(self, db_connection):
        """Verify temperature anomaly is reasonable (-5 to 5)."""
        result = db_connection.execute(text("""
            SELECT COUNT(*) as cnt FROM fact_temperature_anomaly
            WHERE temp_anomaly_c < -5 OR temp_anomaly_c > 5
        """))
        assert result.fetchone()[0] == 0

    def test_co2_ppm_is_reasonable(self, db_connection):
        """Verify CO2 ppm is reasonable (300-500)."""
        result = db_connection.execute(text("""
            SELECT COUNT(*) as cnt FROM fact_temperature_anomaly
            WHERE co2_ppm < 300 OR co2_ppm > 500
        """))
        assert result.fetchone()[0] == 0


class TestFactCarbonPrices:
    """Test fact_carbon_prices table data."""

    def test_fact_carbon_prices_has_records(self, db_engine):
        """Verify fact_carbon_prices has records."""
        count = get_table_row_count(db_engine, "fact_carbon_prices")
        assert count > 0, "fact_carbon_prices should have records"

    def test_carbon_prices_are_positive(self, db_connection):
        """Verify carbon prices are positive."""
        result = db_connection.execute(text("""
            SELECT COUNT(*) as cnt FROM fact_carbon_prices
            WHERE price <= 0
        """))
        assert result.fetchone()[0] == 0


class TestFactClimateEvents:
    """Test fact_climate_events table data."""

    def test_fact_climate_events_has_records(self, db_engine):
        """Verify fact_climate_events has records."""
        count = get_table_row_count(db_engine, "fact_climate_events")
        assert count > 0, "fact_climate_events should have records"

    def test_severity_score_is_valid(self, db_connection):
        """Verify severity score is between 1 and 10."""
        result = db_connection.execute(text("""
            SELECT COUNT(*) as cnt FROM fact_climate_events
            WHERE severity_score < 1 OR severity_score > 10
        """))
        assert result.fetchone()[0] == 0


class TestDataConsistency:
    """Test data consistency across tables."""

    def test_all_fact_tables_have_date_references(self, db_connection):
        """Verify all fact tables have valid date_sk references."""
        fact_tables = [
            "fact_co2_emissions",
            "fact_energy_mix",
            "fact_temperature_anomaly",
            "fact_carbon_prices",
            "fact_climate_events"
        ]
        for table in fact_tables:
            result = db_connection.execute(text(f"""
                SELECT COUNT(*) as cnt FROM {table}
                WHERE date_sk NOT IN (SELECT date_sk FROM dim_date)
            """))
            assert result.fetchone()[0] == 0, f"{table} has invalid date_sk references"

    def test_all_fact_tables_have_country_references(self, db_connection):
        """Verify fact tables with country_sk have valid references."""
        result = db_connection.execute(text("""
            SELECT COUNT(*) as cnt FROM fact_co2_emissions
            WHERE country_sk NOT IN (SELECT country_sk FROM dim_country)
        """))
        assert result.fetchone()[0] == 0

    def test_no_orphaned_records_in_fact_tables(self, db_connection):
        """Verify no orphaned records in fact tables."""
        tables_with_region = ["fact_temperature_anomaly"]
        for table in tables_with_region:
            result = db_connection.execute(text(f"""
                SELECT COUNT(*) as cnt FROM {table}
                WHERE region_sk NOT IN (SELECT region_sk FROM dim_region)
            """))
            assert result.fetchone()[0] == 0