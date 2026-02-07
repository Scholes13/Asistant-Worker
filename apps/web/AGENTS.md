# AGENTS.md - apps/web

Instruksi ini berlaku untuk area `apps/web`.

## Parent Rules
- Wajib patuh ke `AGENTS.md` di root repo.
- Jika ada konflik, ikuti root lalu file konfigurasi nyata di folder ini.

## Scope
- Fokus edit: `apps/web/src/**`.
- Jangan edit di folder terlarang: `apps/web/node_modules/**`, `apps/web/.next/**`.

## Runtime & Env
- Framework: Next.js 14 + TypeScript.
- Env utama: `apps/web/.env.local`.
- Env keys canonical:
  - `NEXT_PUBLIC_SUPABASE_URL`
  - `NEXT_PUBLIC_SUPABASE_ANON_KEY`
  - `NEXT_PUBLIC_API_URL`

## Commands
- Install: `npm install`
- Dev: `npm run dev`
- Lint: `npm run lint`
- Build: `npm run build`

## Implementation Notes
- Gunakan API client existing di `apps/web/src/lib/api.ts`.
- Gunakan pola komponen UI yang sudah ada di `apps/web/src/components/ui/**`.
- Jangan rename route dashboard/login tanpa instruksi user.
