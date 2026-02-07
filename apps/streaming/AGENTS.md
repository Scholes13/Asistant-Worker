# AGENTS.md - apps/streaming

Instruksi ini berlaku untuk area `apps/streaming`.

## Parent Rules
- Wajib patuh ke `AGENTS.md` di root repo.
- Jika ada konflik, ikuti root lalu file konfigurasi nyata di folder ini.

## Scope
- Fokus edit: `apps/streaming/app/**`, `apps/streaming/components/**`, `apps/streaming/lib/**`, `apps/streaming/types/**`.
- Jangan edit di folder terlarang: `apps/streaming/node_modules/**`, `apps/streaming/.next/**`.

## Runtime
- Framework: Next.js 14 + TypeScript.
- Catatan port: default dev pakai `3000`; jika `apps/web` aktif bersamaan, gunakan port berbeda.

## Commands
- Install: `npm install`
- Dev: `npm run dev`
- Lint: `npm run lint`
- Build: `npm run build`

## Implementation Notes
- API route lokal ada di `apps/streaming/app/api/**`.
- Jaga konsistensi type shared di `apps/streaming/types/**`.
- Jangan ubah struktur URL `watch/[bookId]/[chapterId]` tanpa instruksi user.
