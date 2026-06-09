# Tests

## Requisitos

```bash
pip install pytest pandas sqlalchemy pymysql python-dotenv
```

## Ejecutar Tests

```bash
pytest
```

## Ejecutar Tests Específicos

```bash
pytest tests/test_database.py
pytest tests/test_data_validation.py
pytest tests/test_dashboard_queries.py
```

## Configuración

Los tests usan las variables de entorno definidas en `.env`:
- `DB_USER`
- `DB_PASSWORD`
- `DB_HOST`
- `DB_PORT`
- `DB_NAME`

## Estructura de Tests

- `conftest.py` - Fixtures y configuración
- `test_database.py` - Tests de conexión y esquema
- `test_data_validation.py` - Tests de validación de datos
- `test_dashboard_queries.py` - Tests de queries del dashboard