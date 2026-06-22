# Project: DarkAtlas
## Purpose
DarkAtlas is an Asset Management System (Track A - Backend Engineering) designed to manage assets (like IPs, domains, subdomains) and their relationships. It provides APIs for CRUD operations, bulk import with deduplication and fault tolerance, graph traversal of asset relationships, and token-based authentication.

## Current Status
- Active feature: None (All tasks completed)
- Overall health: green
- Last updated: 2026-06-22

## Critical Constraints
- Clean / Layered Architecture separating models, schemas, API endpoints, and business logic
- PostgreSQL 15+ and SQLAlchemy
- Dockerized setup with Compose
- High fault tolerance in bulk imports (skip bad records, log errors, continue processing)
- JWT or API Key authentication on write operations
- Pagination on listing endpoints (max 100)

## Active Features
- [asset-management]: Fully completed and verified
- [docker-ci]: GitHub Actions workflow configured and verified

## Known Issues / Tech Debt
- None


