"""Tests for database connection and schema validation."""

import pytest
from sqlalchemy import text


class TestDatabaseConnection:
    """Test database connectivity."""

    def test_db_engine_created(self, db_engine):
        """Verify database engine is created successfully."""
        assert db_engine is not None
        assert db_engine.url.database == "climate_dwh"

    def test_db_connection_successful(self, db_connection):
        """Verify database connection is established."""
        assert db_connection is not None
        assert db_connection.closed is False

    def test_mysql_version(self, db_connection):
        """Verify MySQL version."""
        result = db_connection.execute(text("SELECT VERSION()"))
        version = result.fetchone()[0]
        assert "MySQL" in str(version) or "8" in str(version) or "5" in str(version)


class TestSchemaValidation:
    """Test database schema exists correctly."""

    def test_dim_date_table_exists(self, db_engine):
        """Verify dim_date table exists."""
        columns = get_table_columns(db_engine, "dim_date")
        assert len(columns) > 0

    def test_dim_country_table_exists(self, db_engine):
        """Verify dim_country table exists."""
        columns = get_table_columns(db_engine, "dim_country")
        assert len(columns) > 0

    def test_fact_co2_emissions_table_exists(self, db_engine):
        """Verify fact_co2_emissions table exists."""
        columns = get_table_columns(db_engine, "fact_co2_emissions")
        assert len(columns) > 0

    def test_fact_energy_mix_table_exists(self, db_engine):
        """Verify fact_energy_mix table exists."""
        columns = get_table_columns(db_engine, "fact_energy_mix")
        assert len(columns) > 0

    def test_fact_temperature_anomaly_table_exists(self, db_engine):
        """Verify fact_temperature_anomaly table exists."""
        columns = get_table_columns(db_engine, "fact_temperature_anomaly")
        assert len(columns) > 0

    def test_fact_carbon_prices_table_exists(self, db_engine):
        """Verify fact_carbon_prices table exists."""
        columns = get_table_columns(db_engine, "fact_carbon_prices")
        assert len(columns) > 0

    def test_fact_climate_events_table_exists(self, db_engine):
        """Verify fact_climate_events table exists."""
        columns = get_table_columns(db_engine, "fact_climate_events")
        assert len(columns) > 0


class TestDimDateSchema:
    """Test dim_date table schema."""

    def test_dim_date_has_required_columns(self, db_engine):
        """Verify dim_date has all required columns."""
        columns = get_table_columns(db_engine, "dim_date")
        required = ["date_sk", "record_year", "record_month", "record_year_month"]
        for col in required:
            assert col in columns


class TestDimCountrySchema:
    """Test dim_country table schema."""

    def test_dim_country_has_required_columns(self, db_engine):
        """Verify dim_country has all required columns."""
        columns = get_table_columns(db_engine, "dim_country")
        required = ["country_sk", "country_name", "iso_code"]
        for col in required:
            assert col in columns


class TestFactTablesSchema:
    """Test fact tables have foreign keys."""

    def test_fact_co2_has_date_sk(self, db_engine):
        """Verify fact_co2_emissions has date_sk column."""
        columns = get_table_columns(db_engine, "fact_co2_emissions")
        assert "date_sk" in columns

    def test_fact_co2_has_country_sk(self, db_engine):
        """Verify fact_co2_emissions has country_sk column."""
        columns = get_table_columns(db_engine, "fact_co2_emissions")
        assert "country_sk" in columns

    def test_fact_energy_mix_has_date_sk(self, db_engine):
        """Verify fact_energy_mix has date_sk column."""
        columns = get_table_columns(db_engine, "fact_energy_mix")
        assert "date_sk" in columns

    def test_fact_temperature_has_date_sk(self, db_engine):
        """Verify fact_temperature_anomaly has date_sk column."""
        columns = get_table_columns(db_engine, "fact_temperature_anomaly")
        assert "date_sk" in columns

    def test_fact_carbon_prices_has_date_sk(self, db_engine):
        """Verify fact_carbon_prices has date_sk column."""
        columns = get_table_columns(db_engine, "fact_carbon_prices")
        assert "date_sk" in columns

    def test_fact_climate_events_has_date_sk(self, db_engine):
        """Verify fact_climate_events has date_sk column."""
        columns = get_table_columns(db_engine, "fact_climate_events")
        assert "date_sk" in columns