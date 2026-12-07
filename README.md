# PanelVpn — Local MVP

Multi-Server VPN Subscription and Reseller Management Platform.

## Stack

- **Backend:** Python 3.12, FastAPI, Pydantic v2, SQLAlchemy 2.x, Alembic, PostgreSQL 16
- **Frontend:** Next.js 15 (App Router), TypeScript, React 18, Persian (FA) / RTL
- **Infrastructure:** Docker Compose, PostgreSQL 16, Redis 7

## Quick start

```bash
cp .env.example .env
docker compose up -d
```

## Development phases

Phases 0–8 are executed sequentially. After each phase:

1. Summarize changed files.
2. Report commands actually executed.
3. Report test results.
4. List known issues.
5. Stop and request approval before proceeding to the next phase.
