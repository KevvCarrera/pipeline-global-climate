import pytest
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, inspect
from sqlalchemy.orm import sessionmaker

load_dotenv()

DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "kev12345")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_NAME = os.getenv("DB_NAME", "climate_dwh")


@pytest.fixture(scope="session")
def db_engine():
    """Create database engine for testing."""
    engine = create_engine(
        f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    )
    return engine


@pytest.fixture(scope="session")
def db_connection(db_engine):
    """Provide a database connection for tests."""
    connection = db_engine.connect()
    yield connection
    connection.close()


@pytest.fixture(scope="function")
def db_session(db_engine):
    """Provide a database session for transactional tests."""
    Session = sessionmaker(bind=db_engine)
    session = Session()
    yield session
    session.rollback()
    session.close()


def get_table_row_count(engine, table_name):
    """Helper function to count rows in a table."""
    with engine.connect() as conn:
        result = conn.execute(f"SELECT COUNT(*) as cnt FROM {table_name}")
        return result.fetchone()[0]


def get_table_columns(engine, table_name):
    """Helper function to get column names of a table."""
    inspector = inspect(engine)
    return [col["name"] for col in inspector.get_columns(table_name)]