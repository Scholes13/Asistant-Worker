# AGENTS.md - apps/api

Instruksi ini berlaku untuk area `apps/api`.

## Parent Rules
- Wajib patuh ke `AGENTS.md` di root repo.
- Jika ada konflik, ikuti root lalu file konfigurasi nyata di folder ini.

## Scope
- Fokus edit: `apps/api/app/**`.
- Jangan edit di folder terlarang: `apps/api/node_modules/**`, `apps/api/app/**/__pycache__/**`.

## Runtime & Env
- Stack: FastAPI + Celery.
- Env utama: `apps/api/.env` (template: `apps/api/.env.example`).
- Env keys canonical:
  - `SUPABASE_URL`
  - `SUPABASE_SERVICE_KEY`
  - `REDIS_URL`
  - `API_HOST`, `API_PORT`, `DEBUG`, `CORS_ORIGINS`
  - optional: `API_ID`, `API_HASH`

## Commands
- Install deps: `pip install -r requirements.txt`
- Run API: `uvicorn app.main:app --reload --host 0.0.0.0 --port 8000`
- Run Celery: `celery -A app.tasks.celery_app worker --loglevel=info -Q mirror,download -P solo`

## Implementation Notes
- Endpoint v1 berada di `apps/api/app/api/v1/**`.
- Business logic di `apps/api/app/services/**`.
- Schema di `apps/api/app/schemas/**`.
- Jangan ubah kontrak response endpoint existing tanpa instruksi user.
