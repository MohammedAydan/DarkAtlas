# DarkAtlas Asset Management System (Track A)

DarkAtlas is a production-ready, dockerized backend system built using **FastAPI** and **PostgreSQL** designed to manage enterprise assets (e.g., domains, subdomains, IPs) and their self-referential relationships. It is highly optimized for high-volume ingestion and resilient bulk imports.

---

## 🚀 Quick Start (Single Command)

To run the entire system (including the FastAPI backend and the PostgreSQL database) locally, execute:

```bash
docker-compose up --build
```

The application will start automatically. You can access the API documentation (Swagger UI) at:
👉 **[http://localhost:8000/docs](http://localhost:8000/docs)**

---

## ⚙️ Environment Variables

A template is provided in `.env.example`. The variables used by the container are:

| Variable | Description | Default in Development |
|----------|-------------|-------------------------|
| `DATABASE_URL` | Async connection string for PostgreSQL | `postgresql+asyncpg://darkatlas_user:darkatlas_password@db:5432/darkatlas_db` |
| `DATABASE_URL_SYNC` | Sync connection string for Alembic | `postgresql://darkatlas_user:darkatlas_password@db:5432/darkatlas_db` |
| `API_KEY` | Secret Key used to authenticate write endpoints | `secret-key-12345` |

---

## 🗄️ Database Schema & Architecture Decisions

### 1. Unified Asset Entity with JSONB Metadata (ADR-001)
Instead of having disjointed tables for domains, subdomains, or IPs, we use a single `assets` table. To keep it flexible for custom asset information (e.g., ports, owners, registrar details), a PostgreSQL `JSONB` column named `metadata` is used. This offers document-like flexibility with high-performance indexing.

### 2. Self-Referential Many-to-Many Relationships
The `asset_relationships` table allows linking assets to each other (e.g. mapping a subdomain to its main domain, or an IP to a service).
- `source_asset_id` (FK to `Asset.id`)
- `target_asset_id` (FK to `Asset.id`)
- `relationship_type` (e.g. `subdomain_to_domain`)

---

## 📥 Ingestion & Resilient Deduplication Engine

The ingestion pipeline handles incoming data through a smart **Deduplication & Merge Algorithm**:
1. **Uniqueness Check**: Matches records by a composite key of `(value, type)`.
2. **Merge Behavior**:
   - If an asset exists: the `last_seen` timestamp is updated to the current time, unique tags are merged, and metadata keys are merged (new keys override old values).
   - If the existing asset has a `stale` status, it is automatically toggled back to `active`.
3. **Fault Tolerance**:
   - Bulk imports are processed record-by-record inside a transaction block.
   - If one record is malformed (fails Pydantic schema validation or database constraints), it fails individually, logs the error, and records it in the response payload. The remaining valid records in the batch are imported successfully.

---

## 🛣️ API Endpoints Summary

### Authenticated Endpoints (Requires `X-API-KEY` header)
- `POST /api/v1/assets`: Create a single asset.
- `PUT /api/v1/assets/{id}`: Update an asset's attributes.
- `DELETE /api/v1/assets/{id}`: Delete an asset and cascade its relationships.
- `POST /api/v1/assets/import`: Bulk import a list of assets with deduplication and fault tolerance.
- `POST /api/v1/assets/relationships`: Create a relationship link between two assets.

### Public Endpoints
- `GET /api/v1/assets`: List assets with filtering by `type` or `status`, partial search by `value`, and pagination (max limit enforced at 100).
- `GET /api/v1/assets/{id}`: Get details of a single asset.
- `GET /api/v1/assets/{id}/graph`: Retrieve a target asset, all its first-degree relationships, and their linked asset details.

---

## 🧪 Local Testing

To run the automated integration tests locally (using an in-memory SQLite database via `aiosqlite`):

```bash
# 1. Create a virtual environment
python -m venv .venv
# 2. Activate it (PowerShell)
.venv\Scripts\Activate.ps1
# 3. Install dependencies
pip install -r requirements.txt
# 4. Run tests
python -m pytest -v
```
