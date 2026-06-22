# Feature Context: Asset Management System

## Files to Create/Modify
- `requirements.txt`
- `Dockerfile`
- `docker-compose.yml`
- `.env.example`
- `.env`
- `app/__init__.py`
- `app/main.py`
- `app/core/config.py`
- `app/core/database.py`
- `app/core/security.py`
- `app/models/base.py`
- `app/models/asset.py`
- `app/schemas/asset.py`
- `app/crud/asset.py`
- `app/api/endpoints.py`
- `app/tests/conftest.py`
- `app/tests/test_asset.py`
- `alembic.ini`
- `README.md`
- `.gitignore`

## New Dependencies to Add
- `fastapi`
- `uvicorn`
- `sqlalchemy[asyncio]`
- `alembic`
- `pydantic`
- `pydantic-settings`
- `asyncpg`
- `psycopg2-binary`
- `python-jose[cryptography]`
- `pytest`
- `pytest-asyncio`
- `httpx`

## Environment Variables Needed
- `DATABASE_URL`: PostgreSQL database connection string
- `API_KEY`: Key to validate write operations
- `JWT_SECRET_KEY`: Secret key for token verification (if JWT is preferred)

## Open Questions
1. Should we support BOTH API Key and JWT, or just a simple robust API Key middleware to facilitate programmatic bulk imports?
   - *Decision*: A robust API Key auth is typically preferred for automation scripts and programmatic ingestion. We will support an API Key check (passed in `X-API-KEY` header). Let's document this in DECISIONS.md.
