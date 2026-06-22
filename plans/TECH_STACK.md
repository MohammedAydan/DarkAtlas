# Tech Stack

## Runtime
| Layer | Technology | Version | Notes |
|-------|-----------|---------|-------|
| Language | Python | 3.11+ | Modern type hinting and async support |
| Package Manager | pip | latest | |

## Backend
| Layer | Technology | Version | Notes |
|-------|-----------|---------|-------|
| Web Framework | FastAPI | latest | High performance, automatic Swagger docs |
| ASGI Server | Uvicorn | latest | |
| ORM | SQLAlchemy | 2.0+ | Modern async/sync ORM |
| Migrations | Alembic | latest | DB migrations manager |
| Validation | Pydantic | 2.x | Data validation and settings management |
| DB Driver | asyncpg / psycopg2 | latest | For async/sync database operations |
| Auth | PyJWT / python-jose | latest | Token-based auth |

## Infrastructure
| Layer | Technology | Notes |
|-------|-----------|-------|
| Database | PostgreSQL 15 | Relational DB with JSONB support |
| Container | Docker & Docker Compose | Containerization of FastAPI and DB |

## Dev Tooling
| Tool | Version | Config File |
|------|---------|------------|
| Testing | pytest + pytest-asyncio | `pyproject.toml` or `pytest.ini` |
| Linter/Formatter | Ruff / Black | |

## Key Conventions
- Use async database operations where appropriate.
- Database models in `app/models/` and Pydantic schemas in `app/schemas/`.
- Config read from `.env` via Pydantic settings.
