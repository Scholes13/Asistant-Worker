# AGENTS.md - apps/worker

Instruksi ini berlaku untuk area `apps/worker`.

## Parent Rules
- Wajib patuh ke `AGENTS.md` di root repo.
- Jika ada konflik, ikuti root lalu file konfigurasi nyata di folder ini.

## Scope
- Fokus edit: `apps/worker/src/**`.
- Jangan edit di folder terlarang: `apps/worker/src/**/__pycache__/**`.

## Runtime & Env
- Stack: Python worker (Pyrogram).
- Env utama: `apps/worker/.env` (template: `apps/worker/.env.example`).
- Env keys canonical:
  - `SUPABASE_URL`
  - `SUPABASE_SERVICE_KEY`
  - `REDIS_URL`
  - `API_ID`, `API_HASH`, `SESSION_STRING`
  - anti-ban keys (`MIN_DELAY_SECONDS`, `MAX_DELAY_SECONDS`, dst.)

## Commands
- Install deps: `pip install -r requirements.txt`
- Run worker: `python -m src.main`
- Generate session: `python -m src.telegram_client`

## Implementation Notes
- Patuhi anti-ban logic yang sudah ada.
- Hindari upload concurrent ke channel yang sama.
- Saat ubah retry/delay behavior, pertahankan kompatibilitas konfigurasi env.
