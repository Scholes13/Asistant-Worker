# AGENTS.md - Moviestream Codex Instructions

Tujuan file ini: mencegah mismatch antara aksi Codex dan setup project aktual.

## 1) Source of Truth
- Ikuti urutan ini saat ada konflik dokumentasi:
  1. File konfigurasi nyata di repo (`.env.example`, `package.json`, `requirements.txt`, `docker/docker-compose.yml`)
  2. `docs/RUNNING_GUIDE.md`
  3. `README.md`
  4. `docs/PRD.md` (untuk product context, bukan sumber command runtime)
- Jangan mengambil aturan dari `node_modules/**`.

## 2) Struktur Monorepo Aktif
- `apps/web`: Next.js admin dashboard (port `3000`).
- `apps/api`: FastAPI hub (port `8000`) + Celery queue worker.
- `apps/worker`: Pyrogram worker untuk Telegram tasks.
- `apps/streaming`: Next.js public streaming site (dev default juga `3000`, jadi jangan dijalankan bersamaan dengan `apps/web` di port default).

## 3) Runtime Prasyarat
- Node.js >= 18.
- Python >= 3.11.
- Redis aktif dan bisa diakses dari `REDIS_URL`.
- Supabase project tersedia.
- Jangan hardcode secret; gunakan env vars.

## 4) Canonical Env Keys (jangan diubah namanya tanpa request user)
- API (`apps/api/.env`):
  - `SUPABASE_URL`
  - `SUPABASE_SERVICE_KEY`
  - `REDIS_URL`
  - `API_HOST`, `API_PORT`, `DEBUG`, `CORS_ORIGINS`
  - opsional: `API_ID`, `API_HASH`
- Worker (`apps/worker/.env`):
  - `SUPABASE_URL`
  - `SUPABASE_SERVICE_KEY`
  - `REDIS_URL`
  - `API_ID`, `API_HASH`, `SESSION_STRING`
  - anti-ban keys (`MIN_DELAY_SECONDS`, `MAX_DELAY_SECONDS`, dst.)
- Web (`apps/web/.env.local`):
  - `NEXT_PUBLIC_SUPABASE_URL`
  - `NEXT_PUBLIC_SUPABASE_ANON_KEY`
  - `NEXT_PUBLIC_API_URL`

## 5) Canonical Commands (Windows PowerShell)
- API:
  - `cd apps/api`
  - `pip install -r requirements.txt`
  - `uvicorn app.main:app --reload --host 0.0.0.0 --port 8000`
- Celery:
  - `cd apps/api`
  - `celery -A app.tasks.celery_app worker --loglevel=info -Q mirror,download -P solo`
- Worker:
  - `cd apps/worker`
  - `pip install -r requirements.txt`
  - `python -m src.main`
- Web:
  - `cd apps/web`
  - `npm install`
  - `npm run dev`
- Streaming:
  - `cd apps/streaming`
  - `npm install`
  - `npm run dev`

## 6) Guardrails Saat Codex Mengedit
- Selalu tentukan target app terlebih dulu (`web`, `api`, `worker`, atau `streaming`).
- Dilarang edit:
  - `**/node_modules/**`
  - `**/.next/**`
  - `**/__pycache__/**`
  - `temp/**`
- Jangan rename env key atau endpoint tanpa instruksi eksplisit.
- Pertahankan prinsip arsitektur: `apps/api` sebagai hub; worker/clients integrasi via API + Supabase.
- Untuk kode worker Telegram, patuhi anti-ban delays yang sudah ada di project.

## 7) Verification Sebelum Klaim Selesai
- Jalankan verifikasi minimal sesuai area yang diubah:
  - frontend: `npm run lint` atau `npm run build` bila relevan
  - python/api/worker: command run/smoke yang relevan
- Jika verifikasi tidak dijalankan, nyatakan eksplisit bahwa belum diverifikasi.

## 8) Saat Menemukan Mismatch
- Stop perubahan tambahan.
- Laporkan mismatch dengan referensi file konkret.
- Berikan usulan perbaikan minimum (minimal patch), jangan melakukan sinkronisasi besar tanpa persetujuan user.
