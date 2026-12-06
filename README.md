# DinePilot AI — Intelligent Restaurant Management & Voice Agent

A full-stack, zero-cost ($0) restaurant operations platform with a bilingual (English & Hindi) AI voice & chat agent backed by shared, validated business services.

## Phase 0 Quick Start (Local Development)

### 1. Start PostgreSQL, Redis, and Mailpit
```bash
docker compose up -d
```
- **PostgreSQL 16**: `localhost:5433` (`btree_gist` & `pg_trgm` enabled automatically on fresh volume)
- **Redis 7**: `localhost:6379`
- **Mailpit (Local Email Inbox)**: http://localhost:8025

### 2. Run Backend Migrations, Seed Data & API
```bash
cd backend
source .venv/bin/activate
alembic upgrade head
python -m app.db.seed
uvicorn app.main:app --reload --port 8000
```
- **API Health**: http://localhost:8000/api/v1/health
- **Swagger Docs**: http://localhost:8000/docs

#### Seeded Staff Logins (Dev Password: `Password123!`)
| Role | Email |
| :--- | :--- |
| Owner | `owner@dinepilot.local` |
| Manager | `manager@dinepilot.local` |
| Receptionist | `reception@dinepilot.local` |
| Kitchen Staff | `kitchen@dinepilot.local` |

### 3. Start Frontend Shell
```bash
cd frontend
npm run dev
```
- **Frontend UI**: http://localhost:3000

### 4. Run Tests & Linting
```bash
# Backend
cd backend && .venv/bin/pytest && .venv/bin/ruff check .

# Frontend
cd frontend && npm run lint && npm run build
```
