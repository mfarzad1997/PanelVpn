# PanelVpn — Agent Instructions

## Project

Local MVP of a multi-server VPN subscription and reseller management platform.

## Stack

- Backend: Python 3.12, FastAPI, Pydantic v2, SQLAlchemy 2.x, Alembic, PostgreSQL 16
- Frontend: Next.js 15 (App Router), TypeScript, React 18, Persian (FA) / RTL
- Infra: Docker Compose, PostgreSQL 16, Redis 7

## Commands

Backend:

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
uvicorn app.main:app --reload --port 8000
```

Frontend:

```bash
cd frontend
npm install
npm run dev
```

## Rules

- Never trust prices sent by the frontend; the backend must calculate the applicable reseller price.
- Use integer minor units for all financial amounts; never floating point.
- Never overwrite wallet history; use immutable ledger entries and compensating transactions.
- Never expose server credentials or private keys to reseller accounts.
- User-facing UI must be in Persian (FA) with RTL direction.
- Simulated data from the FakeProvider must be clearly labeled as test data.

## Phases

Work is executed in phases (0–8). At the end of each phase: summarize changed files, report executed commands, report test results, list known issues, and stop for approval before the next phase.
