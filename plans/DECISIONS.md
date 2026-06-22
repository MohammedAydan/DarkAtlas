# Architecture Decisions

## ADR-001: JSONB for Asset Metadata
- **Date:** 2026-06-22
- **Status:** Accepted
- **Context:** Assets have diverse properties depending on their type (IP, domain, subdomain, etc.). Hardcoding columns for every possible asset property results in a bloated schema with many NULL values and poor flexibility.
- **Decision:** Use PostgreSQL's `JSONB` data type for the `metadata` column on the `Asset` table.
- **Alternatives considered:** EAV (Entity-Attribute-Value) pattern, separate tables per asset type.
- **Consequences:** Provides document-like flexibility while allowing efficient indexing and querying via PostgreSQL JSONB operators, with much simpler application-level models.

## ADR-002: Dockerized Database and App Environment
- **Date:** 2026-06-22
- **Status:** Accepted
- **Context:** The system needs to run predictably across different machines (development, testing, and production) with minimal host dependencies.
- **Decision:** Containerize both the FastAPI app and PostgreSQL database using Docker and Docker Compose.
- **Alternatives considered:** Local installation of PostgreSQL.
- **Consequences:** Ensures a consistent runtime environment, isolates PostgreSQL database files using volumes, and enables starting the entire application with a single command.

## ADR-003: API Key Authentication for Write Operations
- **Date:** 2026-06-22
- **Status:** Accepted
- **Context:** Write operations (POST, PUT, DELETE, Import) need authentication. However, bulk imports and asset ingestion are typically performed by automated programmatic scripts/agents rather than individual interactive frontend users.
- **Decision:** Implement API Key authentication via custom header (`X-API-KEY`) rather than OAuth2/JWT flows.
- **Alternatives considered:** JWT authentication with login endpoint.
- **Consequences:** Reduces complexity, does not require database-backed user management table, fits programmatic ingestion use case perfectly, and is secure as long as keys are configured via environment variables and connections use TLS.

