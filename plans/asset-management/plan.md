# Feature Plan: Asset Management System Backend

## Goal
Implement a fully functional, dockerized, and secured FastAPI backend for the DarkAtlas Asset Management System featuring SQLAlchemy database models, Alembic migrations, duplicate prevention (deduplication) logic, robust error handling (fault tolerance) during bulk import, and relationship graph endpoints.

## Acceptance Criteria
- [ ] **Docker Setup**: System runs cleanly using `docker-compose up --build` with two services: FastAPI (Uvicorn) and PostgreSQL (15+).
- [ ] **Database Schema**: 
  - `Asset` table with `id` (UUID), `type` (Enum: domain, subdomain, ip), `value` (String), `status` (Enum: active, stale, archived), `first_seen` (DateTime), `last_seen` (DateTime), `source` (String), `tags` (JSON/Array), and `metadata` (JSONB). Indexes on `type`, `value`, and `status`.
  - `AssetRelationship` table representing a self-referential many-to-many relationship with `id`, `source_asset_id` (FK), `target_asset_id` (FK), and `relationship_type` (String).
- [ ] **Alembic Migrations**: All tables initialized and managed using Alembic migration scripts.
- [ ] **Bulk Import & Deduplication**:
  - Endpoint `/api/v1/assets/import` accepting a bulk list of assets.
  - Duplicate check using composite key (`value` + `type`).
  - If duplicate exists: merge `tags` (only unique tags), merge `metadata` dictionary keys, update `last_seen` to current time. If status was `stale`, update to `active`.
  - Fault tolerance: malformed asset definitions within the bulk import list fail individually and log errors, without causing the whole batch/import to fail.
- [ ] **REST API Endpoints**:
  - Full CRUD operations for individual assets (`GET`, `POST`, `PUT`, `DELETE` under `/api/v1/assets`).
  - Advanced List endpoint (`GET /api/v1/assets`) with pagination (limit max 100), sorting, and filtering by `type` or `status`, plus partial search in `value`.
  - Graph Endpoint (`GET /api/v1/assets/{id}/graph`) that returns the target asset alongside its first-degree related assets.
- [ ] **Authentication**:
  - API Key or JWT token auth for all write endpoints (POST, PUT, DELETE). Read endpoints can be public.
  - Secret key and connection strings read from environment variables; no secrets printed to logs/console.
- [ ] **Testing**:
  - Automated tests using `pytest` and `httpx.AsyncClient`.
  - Tests verify: deduplication logic, filtering/pagination, graph retrieval, and write endpoint security.

## Approach
1. **Directory Setup**: Create directories (`app/core`, `app/models`, `app/schemas`, `app/crud`, `app/api`, `app/tests`).
2. **Environment & Docker**: Setup `Dockerfile`, `docker-compose.yml`, `requirements.txt`, and `.env.example`.
3. **Database & Alembic**: Configure SQLAlchemy database setup, define tables, and initialize Alembic.
4. **CRUD & Deduplication Logic**: Implement base database sessions, CRUD operations, bulk import, and deduplication/merge routines.
5. **API Layer**: Create Pydantic schemas, endpoints for CRUD, list, import, and graph, and secure them with API-key or JWT verification.
6. **Tests**: Add automated unit/integration tests and run them.
7. **Refinements**: Verify, document, format code, and compile README.

## Scope
- **In-Scope**:
  - Backend REST API using FastAPI.
  - SQLAlchemy Async/Sync database access.
  - Alembic migrations.
  - PostgreSQL database.
  - Bulk import with deduplication and error handling.
  - API Token/Key Authentication.
  - Pytest testing suite.
- **Out-of-Scope**:
  - Frontend user interface (only automatic `/docs` swagger is needed).
  - Production cloud deployment pipelines.
  - N-degree relationship pathfinding (only first-degree connections are in-scope).

## Dependencies on other features/systems
- Docker and Docker Compose installed on host system.
- Python 3.11+ environment for development/testing outside Docker.

## Estimated complexity
- **Complexity**: L (Large)
