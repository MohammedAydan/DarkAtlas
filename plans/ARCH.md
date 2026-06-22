# System Architecture

## Overview
DarkAtlas is an Asset Management System with a FastAPI backend and a PostgreSQL database. It follows a layered architecture to cleanly separate concerns.

## Architecture Pattern
Layered / Clean Architecture:
- **API Layer**: Exposes REST endpoints, handles request validation using Pydantic, and formats responses.
- **CRUD / Service Layer**: Contains database access patterns and business logic (like deduplication and relationship mapping).
- **Models / Data Layer**: Database schemas defined using SQLAlchemy.
- **Core Layer**: Shared configuration, security, logger setup, and database session lifecycles.

## System Diagram
```mermaid
graph TD
    Client[Client / API User] -->|HTTP Request| API[API Endpoints / FastAPI]
    API -->|Validation| Schema[Pydantic Schemas]
    API -->|CRUD Operations| CRUD[CRUD Service Layer]
    CRUD -->|ORM Mapping| Models[SQLAlchemy Models]
    Models -->|SQL Queries| DB[(PostgreSQL DB)]
    CRUD -->|Fault Tolerant Batch| Import[Bulk Import Engine]
    API -->|Auth Dependency| Security[JWT / API Key Security]
```

## Core Components
| Component | Responsibility | Location |
|-----------|---------------|----------|
| API Endpoints | REST Endpoints (CRUD, List, Graph, Import) | `app/api/...` |
| Schemas | Input validation and output serialization | `app/schemas/...` |
| CRUD Operations | Business logic, DB operations, deduplication | `app/crud/...` |
| Models | SQLAlchemy tables (Asset, AssetRelationship) | `app/models/...` |
| Core Setup | Database connection, JWT security, Config | `app/core/...` |

## Data Flow
1. **Asset Insertion/Import**:
   - Inputs are validated against Pydantic schemas.
   - For bulk import, values are processed in batches. If an asset exists, metadata and tags are merged. If it's new, it is inserted.
2. **Relationship Insertion**:
   - Self-referential relationships are defined between assets.
3. **Retrieval**:
   - Queries fetch active assets with optional pagination, sorting, and filters.
   - Graph queries fetch a target asset and its first-degree adjacent assets.

## Boundaries & Invariants
- Direct database writes must go through the CRUD layer to run deduplication logic.
- Secret keys and JWT parameters must be loaded from environment variables (`.env`).
- Database models must not be exposed directly; Pydantic schemas must represent responses.

## Security Model
- JWT / API Key: Token validation for POST, PUT, DELETE operations.
- Secrets: No hardcoded secrets. Values read via `pydantic-settings` or environment variables.
- Input validation: Full Pydantic validation on all endpoints.
