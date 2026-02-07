# Product Requirements Document (PRD)
# Moviestream Bot - Telegram Video Auto Download & Upload Bot

---

## 📋 Informasi Dokumen

| Field | Detail |
|-------|--------|
| **Nama Produk** | Moviestream Bot |
| **Tipe Produk** | Modular Platform (Telegram Bot + Dashboard + Extensible Workers) |
| **Versi Dokumen** | 1.2 |
| **Tanggal Dibuat** | 1 Februari 2026 |
| **Tanggal Update** | 2 Februari 2026 |
| **Status** | In Development |
| **Author** | Tim Development |

---

## 🏗️ Architecture Vision (Modular Monorepo)

Project ini menggunakan arsitektur **Modular Monorepo** yang memungkinkan penambahan modul baru tanpa merombak sistem:

```
apps/
├── web/              # Dashboard (Control Panel) - Admin UI ✅
├── api/              # Central API Hub - Otak utama semua modul ✅
├── worker/           # Telegram Worker (Pyrogram) - Current ✅
│
# Future Modules (Pluggable):
├── streaming-web/    # Public Streaming Website (untuk user nonton) 📋
├── news-worker/      # News Aggregator Worker 📋
├── gdrive-worker/    # Google Drive Upload Worker �
└── [custom-module]/  # Modul lain sesuai kebutuhan
```

**Keunggulan Arsitektur:**
- **API sebagai Hub**: Semua modul (worker, frontend) berkomunikasi via `apps/api`
- **Database Terpusat**: Supabase dipakai bersama semua modul
- **Queue Terpisah**: Setiap worker punya queue Redis sendiri (mirror, download, news, etc.)
- **Pluggable Workers**: Tambah worker baru tanpa mengganggu yang ada
- **Multi-Frontend**: Dashboard untuk admin, streaming-web untuk public user

---

## �🚀 Development Progress

### Overall Status: 70% Complete (Infrastructure Ready)

| Component | Progress | Status |
|-----------|----------|--------|
| Database Schema | 100% | ✅ Complete |
| Backend API | 90% | ✅ 62+ Routes |
| Frontend Dashboard | 80% | ✅ Analytics & DLQ Done |
| Worker (Pyrogram) | 60% | 🔄 In Progress |
| Monitoring/DLQ | 100% | ✅ Complete |
| External Download | 0% | 📋 Pending |
| Production Deploy | 0% | 📋 Pending |

### ✅ Completed Features (2 Feb 2026)
- [x] Project structure (monorepo: web, api, worker)
- [x] Supabase database setup with 7 migrations
- [x] FastAPI backend with authentication
- [x] Next.js frontend with shadcn/ui
- [x] Pyrogram worker with session management
- [x] Celery + Upstash Redis (cloud) task queue
- [x] Dead Letter Queue (DLQ) for failed task tracking
- [x] Worker health monitoring (CPU/RAM/Disk)
- [x] Queue metrics & dashboard
- [x] Anti-ban system (delays, night mode)
- [x] Development scripts (start.bat, stop.bat)
- [x] Documentation (Running Guide, Monitoring Guide)
- [x] Analytics dashboard with charts (recharts)
- [x] Global loading bar (YouTube-style navigation feedback)
- [x] DLQ Management UI

### 🔄 In Progress
- [ ] Frontend monitoring dashboard UI polish
- [ ] Full mirror job testing end-to-end

### 📋 Next Up
- [ ] External URL download (YouTube, TikTok, etc.)
- [ ] WhatsApp/Telegram notification alerts
- [ ] Production deployment

### 🔮 Future Modules (Roadmap)
- [ ] `apps/streaming-web` - Public website untuk streaming video
- [ ] `apps/news-worker` - News aggregator dari berbagai sumber
- [ ] `apps/gdrive-worker` - Upload backup ke Google Drive

---

## 1. 🎯 Executive Summary

**Moviestream Bot** adalah Telegram Bot yang secara otomatis mendownload video dari berbagai sumber (URL, channel Telegram lain) dan mengupload ulang video tersebut ke channel/grup Telegram yang ditentukan. Bot ini dirancang untuk mempermudah kurasi dan distribusi konten video.

---

## 2. 📌 Problem Statement

### Masalah yang Dihadapi:
- Download video manual dari berbagai sumber memakan waktu
- Upload ulang ke Telegram channel sangat repetitif
- Kesulitan mengelola banyak video sekaligus
- Tidak ada sistem otomatisasi untuk workflow download-upload

### Solusi yang Ditawarkan:
Bot Telegram yang dapat:
- Mendeteksi dan download video secara otomatis dari URL yang diberikan
- Forward/upload video ke channel tujuan secara otomatis
- Menyediakan antrian (queue) untuk batch processing
- Mendukung berbagai platform video populer

---

## 3. 🎯 Goals & Objectives

### Product Goals:
- [ ] Bot dapat download video dari minimal 5 platform populer
- [ ] Auto upload ke channel Telegram dengan caption
- [ ] Support video hingga 2GB (limit Telegram)
- [ ] Processing queue untuk multiple videos
- [ ] Uptime 99%

### Success Criteria:
- [ ] Download success rate > 95%
- [ ] Upload success rate > 95%
- [ ] Processing time < 5 menit per video (tergantung size)

---

## 4. 👥 Target Users

| User Type | Deskripsi | Use Case |
|-----------|-----------|----------|
| **Channel Admin** | Pengelola channel Telegram | Auto-post video ke channel |
| **Content Curator** | Pengumpul konten video | Mengumpulkan video dari berbagai sumber |
| **Personal Use** | Pengguna individu | Backup/download video favorit |

---

## 5. 🚀 Features & Requirements

### 5.1 Core Features (MVP)

#### F1: Video Download dari External Sources
| ID | Requirement | Priority | Status |
|----|-------------|----------|--------|
| F1.1 | Download dari URL langsung (direct link) | P0 | 🔴 To Do |
| F1.2 | Download dari YouTube | P0 | 🔴 To Do |
| F1.3 | Download dari Instagram | P1 | 🔴 To Do |
| F1.4 | Download dari TikTok | P1 | 🔴 To Do |
| F1.5 | Download dari Twitter/X | P1 | 🔴 To Do |
| F1.6 | Download dari Facebook | P2 | 🔴 To Do |
| F1.7 | Quality selection (360p, 480p, 720p, 1080p) | P1 | 🔴 To Do |

#### F1B: Video Download dari Telegram Channel (Channel Mirroring)
| ID | Requirement | Priority | Status |
|----|-------------|----------|--------|
| F1B.1 | Download semua video dari Channel Telegram | P0 | 🔴 To Do |
| F1B.2 | Download video berdasarkan range tanggal | P1 | 🔴 To Do |
| F1B.3 | Download video berdasarkan jumlah (last N videos) | P1 | 🔴 To Do |
| F1B.4 | Skip video yang sudah pernah didownload (duplicate check) | P0 | 🔴 To Do |
| F1B.5 | Support private channel (dengan join/invite link) | P1 | 🔴 To Do |
| F1B.6 | Support public channel (dengan username) | P0 | 🔴 To Do |
| F1B.7 | Filter by media type (video only, video+photo, all) | P1 | 🔴 To Do |
| F1B.8 | Preserve original caption | P1 | 🔴 To Do |
| F1B.9 | Real-time sync (auto-download new posts) | P1 | 🔴 To Do |

#### F2: Video Upload
| ID | Requirement | Priority | Status |
|----|-------------|----------|--------|
| F2.1 | Upload ke channel Telegram | P0 | 🔴 To Do |
| F2.2 | Upload ke grup Telegram | P0 | 🔴 To Do |
| F2.3 | Auto-generate thumbnail | P1 | 🔴 To Do |
| F2.4 | Custom caption template | P1 | 🔴 To Do |
| F2.5 | Schedule upload | P2 | 🔴 To Do |

#### F3: Bot Commands
| ID | Command | Deskripsi | Priority |
|----|---------|-----------|----------|
| F3.1 | `/start` | Welcome message & help | P0 |
| F3.2 | `/help` | Daftar command | P0 |
| F3.3 | `/download <url>` | Download video dari URL | P0 |
| F3.4 | `/upload` | Upload video terakhir ke channel | P0 |
| F3.5 | `/auto <url>` | Download + Auto upload | P0 |
| F3.6 | `/queue` | Lihat antrian download | P1 |
| F3.7 | `/cancel` | Batalkan proses | P1 |
| F3.8 | `/settings` | Pengaturan bot | P1 |
| F3.9 | `/setchannel <channel_id>` | Set target channel untuk upload | P0 |
| F3.10 | `/status` | Status bot & storage | P1 |

#### F3B: Channel Mirroring Commands
| ID | Command | Deskripsi | Priority |
|----|---------|-----------|----------|
| F3B.1 | `/mirror <source> <target>` | Mirror semua video dari CH A ke CH B | P0 |
| F3B.2 | `/mirror <source> <target> --last N` | Mirror N video terakhir | P1 |
| F3B.3 | `/mirror <source> <target> --from DATE` | Mirror dari tanggal tertentu | P2 |
| F3B.4 | `/syncadd <source> <target>` | Tambah auto-sync (real-time mirror) | P0 |
| F3B.5 | `/synclist` | Lihat daftar channel yang di-sync | P1 |
| F3B.6 | `/syncremove <id>` | Hapus auto-sync | P1 |
| F3B.7 | `/clonehistory <source> <target>` | Clone semua history video | P1 |
| F3B.8 | `/previewch <channel>` | Preview info channel (jumlah video, dll) | P1 |

#### F4: Auto-Watch & Sync Features
| ID | Requirement | Priority | Status |
|----|-------------|----------|--------|
| F4.1 | Monitor channel Telegram source (real-time) | P0 | 🔴 To Do |
| F4.2 | Auto-download video baru dari source channel | P0 | 🔴 To Do |
| F4.3 | Auto-upload ke target channel | P0 | 🔴 To Do |
| F4.4 | Filter by keyword/hashtag | P2 | 🔴 To Do |
| F4.5 | Multi-source to single target | P1 | 🔴 To Do |
| F4.6 | Single source to multi-target | P1 | 🔴 To Do |
| F4.7 | Delay/schedule upload (avoid spam detection) | P1 | 🔴 To Do |
| F4.8 | Caption modification (add/remove/replace text) | P2 | 🔴 To Do |

#### F4B: Channel Mirroring Management
| ID | Requirement | Priority | Status |
|----|-------------|----------|--------|
| F4B.1 | Track progress mirroring (X/Y videos done) | P0 | 🔴 To Do |
| F4B.2 | Resume interrupted mirroring | P1 | 🔴 To Do |
| F4B.3 | History log (source → target mapping) | P1 | 🔴 To Do |
| F4B.4 | Duplicate detection (by file hash/id) | P0 | 🔴 To Do |
| F4B.5 | Bandwidth/rate limiting (avoid flood) | P1 | 🔴 To Do |
| F4B.6 | Notification on complete/error | P1 | 🔴 To Do |

#### F5: Admin & Management
| ID | Requirement | Priority | Status |
|----|-------------|----------|--------|
| F5.1 | User authentication (whitelist) | P0 | 🔴 To Do |
| F5.2 | Admin commands | P1 | 🔴 To Do |
| F5.3 | Usage statistics | P2 | 🔴 To Do |
| F5.4 | Error logging | P1 | 🔴 To Do |
| F5.5 | Check Telegram Premium status (worker account) | P0 | 🔴 To Do |
| F5.6 | Auto disk cleanup (when storage > threshold) | P0 | 🔴 To Do |
| F5.7 | Disk space monitoring & alerts | P0 | 🔴 To Do |

#### F6: Streaming & Performance Optimization
| ID | Requirement | Priority | Status |
|----|-------------|----------|--------|
| F6.1 | Streaming upload (pipe download → upload) | P1 | 🔴 To Do |
| F6.2 | Progress update throttling (max 1x per 3 detik) | P0 | 🔴 To Do |
| F6.3 | Media group (album) detection & handling | P0 | 🔴 To Do |
| F6.4 | Concurrent download/upload queue | P1 | 🔴 To Do |
| F6.5 | Bandwidth limiting option | P2 | 🔴 To Do |

#### F7: Disk Management (Critical)
| ID | Requirement | Priority | Status |
|----|-------------|----------|--------|
| F7.1 | Auto-delete file setelah upload sukses | P0 | 🔴 To Do |
| F7.2 | Scheduled cleanup (cron setiap 1 jam) | P0 | 🔴 To Do |
| F7.3 | Disk threshold alert (warning di 80%, stop di 90%) | P0 | 🔴 To Do |
| F7.4 | Max temp file age (auto-delete > 24 jam) | P0 | 🔴 To Do |
| F7.5 | Queue pause ketika disk penuh | P0 | 🔴 To Do |

### 5.2 Future Features (Post-MVP)

| Feature | Deskripsi | Target Release |
|---------|-----------|----------------|
| **Batch Download** | Download multiple URLs sekaligus | v2.0 |
| **Video Compression** | Compress video sebelum upload | v2.0 |
| **Watermark** | Tambah watermark ke video | v2.0 |
| **Trim Video** | Potong video sebelum upload | v2.5 |
| **Cloud Storage** | Integrasi Google Drive/Dropbox | v3.0 |
| **Multi-worker Session** | Support multiple Telegram accounts | v3.0 |

### 5.3 Media Group (Album) Handling

```
┌─────────────────────────────────────────────────────────────────────┐
│                    MEDIA GROUP (ALBUM) SUPPORT                       │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  PROBLEM:                                                           │
│  Film/series sering di-post sebagai album (media group).            │
│  Jika tidak ditangani, video akan terpecah-pecah di target.         │
│                                                                      │
│  SOURCE CHANNEL:                         TARGET CHANNEL:            │
│  ┌─────────────────┐                    ┌─────────────────┐        │
│  │ 📹 Episode 1    │                    │ 📹 Episode 1    │        │
│  │ 📹 Episode 2    │  ═══ MIRROR ═══▶  │ 📹 Episode 2    │        │
│  │ 📹 Episode 3    │   (as album)       │ 📹 Episode 3    │        │
│  │ [ALBUM/GROUP]   │                    │ [ALBUM/GROUP]   │        │
│  └─────────────────┘                    └─────────────────┘        │
│                                                                      │
│  SOLUTION:                                                          │
│  1. Detect media_group_id dari message                              │
│  2. Collect semua message dengan group_id yang sama                 │
│  3. Download semua file dalam group                                 │
│  4. Upload sebagai InputMediaVideo[] (batch)                        │
│  5. Simpan mapping di mirror_history dengan group_id                │
│                                                                      │
│  IMPLEMENTATION:                                                     │
│  ┌────────────────────────────────────────────────────────────┐    │
│  │  async def handle_media_group(messages: List[Message]):     │    │
│  │      group_id = messages[0].media_group_id                  │    │
│  │      media_list = []                                        │    │
│  │                                                              │    │
│  │      for msg in messages:                                   │    │
│  │          file_path = await download_media(msg)              │    │
│  │          media_list.append(InputMediaVideo(file_path))      │    │
│  │                                                              │    │
│  │      await client.send_media_group(target_ch, media_list)   │    │
│  └────────────────────────────────────────────────────────────┘    │
│                                                                      │
└─────────────────────────────────────────────────────────────────────┘
```

### 5.4 Progress Update Throttling

```
┌─────────────────────────────────────────────────────────────────────┐
│                    PROGRESS UPDATE STRATEGY                          │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  PROBLEM:                                                           │
│  Update progress terlalu sering → FloodWait error dari Telegram     │
│                                                                      │
│  ❌ BAD: Update setiap 1%                                           │
│  ┌────────────────────────────────────────────────────────────┐    │
│  │  1% → edit_message                                          │    │
│  │  2% → edit_message                                          │    │
│  │  3% → edit_message  ← FLOOD WAIT! 🚫                        │    │
│  └────────────────────────────────────────────────────────────┘    │
│                                                                      │
│  ✅ GOOD: Throttle dengan interval minimum                          │
│  ┌────────────────────────────────────────────────────────────┐    │
│  │  PROGRESS_UPDATE_INTERVAL = 3  # seconds                    │    │
│  │  last_update_time = 0                                       │    │
│  │                                                              │    │
│  │  def progress_callback(current, total):                     │    │
│  │      now = time.time()                                      │    │
│  │      if now - last_update_time >= PROGRESS_UPDATE_INTERVAL: │    │
│  │          percent = (current / total) * 100                  │    │
│  │          await update_progress_message(percent)             │    │
│  │          last_update_time = now                             │    │
│  └────────────────────────────────────────────────────────────┘    │
│                                                                      │
│  PROGRESS MESSAGE FORMAT:                                           │
│  ┌────────────────────────────────────────────────────────────┐    │
│  │  ⬇️ Downloading: video_title.mp4                            │    │
│  │  ▓▓▓▓▓▓▓▓▓▓░░░░░░░░░░ 50%                                  │    │
│  │  📊 256 MB / 512 MB                                         │    │
│  │  ⚡ Speed: 15.2 MB/s                                        │    │
│  │  ⏱️ ETA: 00:17                                              │    │
│  └────────────────────────────────────────────────────────────┘    │
│                                                                      │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 6. 🏗️ Technical Architecture

### 6.1 Tech Stack (Modern Architecture)

```
┌─────────────────────────────────────────────────────────────────────┐
│                    MODERN TECH STACK                                 │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │  FRONTEND (Next.js 14+)                                      │   │
│  │  ─────────────────────────────────────────────────────────   │   │
│  │  • Framework    : Next.js 14 (App Router)                   │   │
│  │  • Language     : TypeScript                                 │   │
│  │  • Styling      : Tailwind CSS + shadcn/ui                  │   │
│  │  • State        : Zustand / TanStack Query                  │   │
│  │  • Auth         : Supabase Auth (OAuth, Magic Link)         │   │
│  │  • Realtime     : Supabase Realtime Subscriptions           │   │
│  └─────────────────────────────────────────────────────────────┘   │
│                                                                      │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │  BACKEND API (FastAPI)                                       │   │
│  │  ─────────────────────────────────────────────────────────   │   │
│  │  • Framework    : FastAPI (Python 3.11+)                    │   │
│  │  • Task Queue   : Celery + Redis                            │   │
│  │  • Validation   : Pydantic v2                               │   │
│  │  • Docs         : Auto-generated OpenAPI/Swagger            │   │
│  └─────────────────────────────────────────────────────────────┘   │
│                                                                      │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │  DATABASE & BACKEND (Supabase)                               │   │
│  │  ─────────────────────────────────────────────────────────   │   │
│  │  • Database     : PostgreSQL (managed)                      │   │
│  │  • Auth         : Supabase Auth                             │   │
│  │  • Storage      : Supabase Storage (thumbnails, temp)       │   │
│  │  • Realtime     : Supabase Realtime (live progress)         │   │
│  │  • Edge Funcs   : Supabase Edge Functions (optional)        │   │
│  └─────────────────────────────────────────────────────────────┘   │
│                                                                      │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │  TELEGRAM WORKER (Pyrogram)                                  │   │
│  │  ─────────────────────────────────────────────────────────   │   │
│  │  • MTProto      : Pyrogram 2.0+                             │   │
│  │  • Downloader   : yt-dlp                                    │   │
│  │  • Video Proc   : FFmpeg                                    │   │
│  │  • Queue        : Listens to Redis/Celery tasks             │   │
│  └─────────────────────────────────────────────────────────────┘   │
│                                                                      │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │  DEPLOYMENT                                                  │   │
│  │  ─────────────────────────────────────────────────────────   │   │
│  │  • Frontend     : Vercel (Next.js optimized)                │   │
│  │  • Backend API  : Railway / Render / VPS                    │   │
│  │  • Worker       : VPS (Docker) - butuh persistent storage   │   │
│  │  • Database     : Supabase Cloud (free tier available)      │   │
│  └─────────────────────────────────────────────────────────────┘   │
│                                                                      │
└─────────────────────────────────────────────────────────────────────┘
```

### 6.1B Clean Architecture Overview

```
┌─────────────────────────────────────────────────────────────────────┐
│                    SEPARATION OF CONCERNS                            │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  ┌──────────────┐                                                   │
│  │   NEXT.JS    │  • Dashboard UI & User Experience                │
│  │  (Frontend)  │  • User Authentication (Supabase Auth)           │
│  │              │  • Display data from Supabase                    │
│  │              │  • Real-time progress updates                    │
│  │              │  • Send commands to FastAPI                      │
│  └──────┬───────┘                                                   │
│         │                                                            │
│         │ REST API / Commands                                       │
│         ▼                                                            │
│  ┌──────────────┐                                                   │
│  │   FASTAPI    │  • Headless Controller / API Gateway             │
│  │  (Backend)   │  • Validate & authorize requests                 │
│  │              │  • Queue management                              │
│  │              │  • Dispatch tasks to Pyrogram Worker             │
│  │              │  • Rate limiting & anti-abuse                    │
│  └──────┬───────┘                                                   │
│         │                                                            │
│         │ Task Queue (Celery/Redis)                                 │
│         ▼                                                            │
│  ┌──────────────┐                                                   │
│  │  PYROGRAM    │  • Heavy lifting (download/upload)               │
│  │  (Worker)    │  • Telegram MTProto operations                   │
│  │              │  • Video processing (FFmpeg)                     │
│  │              │  • Update progress to Supabase                   │
│  └──────┬───────┘                                                   │
│         │                                                            │
│         │ Read/Write                                                │
│         ▼                                                            │
│  ┌──────────────┐                                                   │
│  │  SUPABASE    │  • Single Source of Truth                        │
│  │  (Database)  │  • All logs, history, progress                   │
│  │              │  • Real-time subscriptions                       │
│  │              │  • User data & settings                          │
│  └──────────────┘                                                   │
│                                                                      │
└─────────────────────────────────────────────────────────────────────┘
```

### 6.1C System Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                           MOVIESTREAM BOT - SYSTEM ARCHITECTURE                  │
└─────────────────────────────────────────────────────────────────────────────────┘

     ┌─────────────┐         ┌─────────────┐         ┌─────────────┐
     │    User     │         │   Admin     │         │  Telegram   │
     │  (Browser)  │         │  (Browser)  │         │   Client    │
     └──────┬──────┘         └──────┬──────┘         └──────┬──────┘
            │                       │                       │
            └───────────┬───────────┘                       │
                        │                                   │
                        ▼                                   │
┌─────────────────────────────────────────────┐            │
│              VERCEL (Frontend)               │            │
│  ┌───────────────────────────────────────┐  │            │
│  │            NEXT.JS 14                  │  │            │
│  │                                        │  │            │
│  │  ┌──────────┐  ┌──────────────────┐   │  │            │
│  │  │  Pages   │  │   Components     │   │  │            │
│  │  │ /dash    │  │ • MirrorPanel    │   │  │            │
│  │  │ /mirror  │  │ • ProgressBar    │   │  │            │
│  │  │ /history │  │ • QueueList      │   │  │            │
│  │  │ /settings│  │ • ChannelPicker  │   │  │            │
│  │  └──────────┘  └──────────────────┘   │  │            │
│  │                                        │  │            │
│  │  ┌──────────────────────────────────┐ │  │            │
│  │  │  Supabase Client (Auth + Data)   │ │  │            │
│  │  └──────────────────────────────────┘ │  │            │
│  └───────────────────────────────────────┘  │            │
└──────────────────────┬──────────────────────┘            │
                       │                                    │
                       │ API Calls                          │
                       ▼                                    │
┌─────────────────────────────────────────────┐            │
│         RAILWAY/RENDER (Backend API)         │            │
│  ┌───────────────────────────────────────┐  │            │
│  │             FASTAPI                    │  │            │
│  │                                        │  │            │
│  │  Endpoints:                            │  │            │
│  │  ├─ POST /api/mirror/start            │  │            │
│  │  ├─ POST /api/mirror/cancel           │  │            │
│  │  ├─ POST /api/sync/add                │  │            │
│  │  ├─ GET  /api/queue/status            │  │            │
│  │  ├─ POST /api/download/url            │  │            │
│  │  └─ GET  /api/channel/preview         │  │            │
│  │                                        │  │            │
│  │  ┌──────────────────────────────────┐ │  │            │
│  │  │  Celery Task Dispatcher          │ │  │            │
│  │  └──────────────────────────────────┘ │  │            │
│  └───────────────────────────────────────┘  │            │
└──────────────────────┬──────────────────────┘            │
                       │                                    │
                       │ Task Queue                         │
                       ▼                                    │
┌─────────────────────────────────────────────┐            │
│                  REDIS                       │            │
│  ┌───────────────────────────────────────┐  │            │
│  │  • Task Queue (Celery Broker)         │  │            │
│  │  • Rate Limiting Counters             │  │            │
│  │  • Session Cache                      │  │            │
│  └───────────────────────────────────────┘  │            │
└──────────────────────┬──────────────────────┘            │
                       │                                    │
                       │ Consume Tasks                      │
                       ▼                                    │
┌─────────────────────────────────────────────┐            │
│              VPS (Telegram Worker)           │◀───────────┘
│  ┌───────────────────────────────────────┐  │     Telegram API
│  │         PYROGRAM WORKER                │  │
│  │                                        │  │
│  │  ┌────────────┐  ┌────────────────┐   │  │
│  │  │ Downloader │  │    Uploader    │   │  │
│  │  │  Service   │  │    Service     │   │  │
│  │  └────────────┘  └────────────────┘   │  │
│  │                                        │  │
│  │  ┌────────────┐  ┌────────────────┐   │  │
│  │  │   yt-dlp   │  │    FFmpeg      │   │  │
│  │  │ (External) │  │  (Thumbnails)  │   │  │
│  │  └────────────┘  └────────────────┘   │  │
│  │                                        │  │
│  │  ┌──────────────────────────────────┐ │  │
│  │  │  Supabase Client (Update Status) │ │  │
│  │  └──────────────────────────────────┘ │  │
│  └───────────────────────────────────────┘  │
└──────────────────────┬──────────────────────┘
                       │
                       │ Read/Write Progress
                       ▼
┌─────────────────────────────────────────────────────────────────────┐
│                        SUPABASE (Cloud)                              │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │                      PostgreSQL                              │   │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │   │
│  │  │  auth_users  │  │ mirror_jobs  │  │ mirror_history│      │   │
│  │  └──────────────┘  └──────────────┘  └──────────────┘      │   │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │   │
│  │  │  sync_rules  │  │download_logs │  │ user_settings│      │   │
│  │  └──────────────┘  └──────────────┘  └──────────────┘      │   │
│  └─────────────────────────────────────────────────────────────┘   │
│                                                                      │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐    │
│  │  Supabase Auth  │  │ Supabase Storage│  │ Realtime Subs   │    │
│  │  (OAuth/Magic)  │  │  (Thumbnails)   │  │ (Live Progress) │    │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘    │
└─────────────────────────────────────────────────────────────────────┘
```

### 6.1D Data Flow Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│                         DATA FLOW                                    │
└─────────────────────────────────────────────────────────────────────┘

1️⃣ USER INITIATES MIRROR REQUEST
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

User (Next.js)                    FastAPI                    Supabase
     │                               │                           │
     │  POST /api/mirror/start       │                           │
     │  {source: "@chA",             │                           │
     │   target: "@chB"}             │                           │
     │ ─────────────────────────────▶│                           │
     │                               │                           │
     │                               │  INSERT mirror_jobs       │
     │                               │  (status: 'queued')       │
     │                               │ ─────────────────────────▶│
     │                               │                           │
     │                               │  job_id: 123              │
     │                               │ ◀─────────────────────────│
     │                               │                           │
     │  {success: true,              │                           │
     │   job_id: 123}                │                           │
     │ ◀─────────────────────────────│                           │
     │                               │                           │
     │                               │  Dispatch to Celery       │
     │                               │ ─────────▶ Redis          │


2️⃣ WORKER PROCESSES THE JOB
━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Pyrogram Worker                  Supabase                   Telegram
     │                               │                           │
     │  Consume task from Redis      │                           │
     │ ◀─────────────────────────────│                           │
     │                               │                           │
     │  UPDATE mirror_jobs           │                           │
     │  SET status = 'running'       │                           │
     │ ─────────────────────────────▶│                           │
     │                               │                           │
     │                               │                           │
     │  Get channel history          │                           │
     │ ─────────────────────────────────────────────────────────▶│
     │                               │                           │
     │  [Video 1, Video 2, ...]      │                           │
     │ ◀─────────────────────────────────────────────────────────│
     │                               │                           │
     │                               │                           │
     │  ┌─ FOR EACH VIDEO ─────────────────────────────────────┐ │
     │  │                            │                          │ │
     │  │  Download video            │                          │ │
     │  │ ─────────────────────────────────────────────────────▶│ │
     │  │                            │                          │ │
     │  │  Upload to target channel  │                          │ │
     │  │ ─────────────────────────────────────────────────────▶│ │
     │  │                            │                          │ │
     │  │  UPDATE mirror_jobs        │                          │ │
     │  │  SET processed_count += 1  │                          │ │
     │  │ ──────────────────────────▶│                          │ │
     │  │                            │                          │ │
     │  │  INSERT mirror_history     │                          │ │
     │  │ ──────────────────────────▶│                          │ │
     │  │                            │                          │ │
     │  │  await human_delay()       │                          │ │
     │  └──────────────────────────────────────────────────────┘ │
     │                               │                           │


3️⃣ REAL-TIME PROGRESS TO FRONTEND
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Next.js (Browser)                Supabase Realtime
     │                               │
     │  Subscribe to mirror_jobs     │
     │  WHERE id = 123               │
     │ ─────────────────────────────▶│
     │                               │
     │                               │  (Worker updates DB)
     │                               │
     │  {processed_count: 50,        │
     │   total: 200,                 │
     │   status: 'running'}          │
     │ ◀───────────────────────────── │  (Realtime push)
     │                               │
     │  Update UI Progress Bar       │
     │  [████████░░░░░░░░] 25%       │
     │                               │
```

### 6.2 Session Architecture (User vs Bot Session)

```
┌─────────────────────────────────────────────────────────────────────┐
│                    SESSION ARCHITECTURE                              │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │                    BOT SESSION (Bot API)                     │   │
│  │  • Menerima commands dari user (/start, /mirror, dll)       │   │
│  │  • Mengirim notifikasi ke user                              │   │
│  │  • TIDAK BISA akses private channel history                 │   │
│  └─────────────────────────────────────────────────────────────┘   │
│                              │                                       │
│                              ▼                                       │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │              USER SESSION (MTProto - Pyrogram)               │   │
│  │  • Akses history dari private/public channel                │   │
│  │  • Download video dari channel                              │   │
│  │  • Upload video ke target channel                           │   │
│  │  • Support Telegram Premium (4GB file limit)                │   │
│  └─────────────────────────────────────────────────────────────┘   │
│                                                                      │
├─────────────────────────────────────────────────────────────────────┤
│  SESSION MODES:                                                      │
│                                                                      │
│  Mode 1: SINGLE WORKER ACCOUNT (Recommended)                        │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │  • Bot owner menyediakan 1 akun Telegram khusus (worker)    │   │
│  │  • Session string di-generate sekali, disimpan di .env      │   │
│  │  • User tidak perlu memberikan credentials apapun           │   │
│  │  • Worker account harus JOIN ke source private channel      │   │
│  │  • ✅ Lebih aman, user tidak expose credentials              │   │
│  └─────────────────────────────────────────────────────────────┘   │
│                                                                      │
│  Mode 2: USER-PROVIDED SESSION (Advanced)                           │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │  • User generate session string sendiri                      │   │
│  │  • User kirim session string ke bot via /setsession          │   │
│  │  • Bot simpan encrypted session per user                     │   │
│  │  • ⚠️ Risiko keamanan: user harus trust bot owner            │   │
│  │  • ✅ User bisa akses private channel mereka sendiri          │   │
│  └─────────────────────────────────────────────────────────────┘   │
│                                                                      │
└─────────────────────────────────────────────────────────────────────┘

GENERATE SESSION STRING:
─────────────────────────
from pyrogram import Client

async def generate_session():
    async with Client("my_account", api_id=API_ID, api_hash=API_HASH) as app:
        print(await app.export_session_string())
        
# Simpan output string ke .env sebagai SESSION_STRING
```

> ⚠️ **PENTING**: Mode 1 (Single Worker) direkomendasikan untuk keamanan. Worker account sebaiknya:
> - Menggunakan nomor HP khusus (bukan nomor pribadi)
> - Sudah di-upgrade ke Telegram Premium (untuk 4GB limit)
> - Sudah join semua private channel yang akan di-mirror

### 6.3 Dependencies

#### Frontend (Next.js)
```json
{
  "dependencies": {
    "next": "^14.0.0",
    "react": "^18.2.0",
    "typescript": "^5.3.0",
    "@supabase/supabase-js": "^2.39.0",
    "@supabase/auth-helpers-nextjs": "^0.9.0",
    "tailwindcss": "^3.4.0",
    "@radix-ui/react-*": "latest",
    "class-variance-authority": "^0.7.0",
    "lucide-react": "^0.300.0",
    "zustand": "^4.4.0",
    "@tanstack/react-query": "^5.0.0",
    "zod": "^3.22.0",
    "react-hook-form": "^7.49.0"
  }
}
```

#### Backend (FastAPI)
```txt
# requirements.txt - FastAPI Backend
fastapi>=0.108.0
uvicorn[standard]>=0.25.0
pydantic>=2.5.0
python-dotenv>=1.0.0

# Supabase
supabase>=2.3.0

# Task Queue
celery>=5.3.0
redis>=5.0.0

# Utilities
httpx>=0.26.0
loguru>=0.7.0

# Auth & Security
python-jose[cryptography]>=3.3.0
passlib[bcrypt]>=1.7.4
```

#### Worker (Pyrogram)
```txt
# requirements.txt - Pyrogram Worker
pyrogram>=2.0.0
TgCrypto>=1.2.0

# Video Processing
yt-dlp>=2024.0.0
ffmpeg-python>=0.2.0

# Supabase Client
supabase>=2.3.0

# Task Queue (Consumer)
celery>=5.3.0
redis>=5.0.0

# Utilities
aiofiles>=23.0.0
aiohttp>=3.9.0
python-dotenv>=1.0.0
loguru>=0.7.0
psutil>=5.9.0
apscheduler>=3.10.0
pytz>=2024.1
```

### 6.4 System Requirements

```
┌─────────────────────────────────────────────────────────────────────┐
│                    DEPLOYMENT REQUIREMENTS                           │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  FRONTEND (Vercel / Cloudflare Pages - FREE FOREVER)               │
│  ┌────────────────────────────────────────────────────────────┐    │
│  │  Vercel Free Tier:                                          │    │
│  │  • Unlimited static sites                                   │    │
│  │  • 100 GB bandwidth/month                                   │    │
│  │  • Auto-deploy from GitHub                                  │    │
│  │  • Custom domain support                                    │    │
│  │  • Edge Functions (serverless)                              │    │
│  │  • ✅ GRATIS SELAMANYA                                      │    │
│  │                                                              │    │
│  │  Cloudflare Pages (Alternatif):                             │    │
│  │  • Unlimited bandwidth                                      │    │
│  │  • Unlimited sites                                          │    │
│  │  • ✅ GRATIS SELAMANYA                                      │    │
│  └────────────────────────────────────────────────────────────┘    │
│                                                                      │
│  BACKEND API + WORKER (Single VPS - $5-12/month)                   │
│  ┌────────────────────────────────────────────────────────────┐    │
│  │  FastAPI + Pyrogram Worker bisa di VPS yang SAMA!           │    │
│  │  Tidak perlu bayar Railway/Render terpisah.                 │    │
│  │                                                              │    │
│  │  Minimum VPS ($5-6/bulan):                                  │    │
│  │  • 1 vCPU, 1GB RAM, 25GB SSD                                │    │
│  │  • Cukup untuk small-medium usage                           │    │
│  │  • Provider: Vultr, DigitalOcean, Contabo                   │    │
│  │                                                              │    │
│  │  Recommended VPS ($12-24/bulan):                            │    │
│  │  • 2 vCPU, 4GB RAM, 50-80GB SSD                             │    │
│  │  • Untuk high volume processing                             │    │
│  │  • FFmpeg butuh RAM untuk transcoding                       │    │
│  │                                                              │    │
│  │  Free Option (Limited):                                     │    │
│  │  • Oracle Cloud Free Tier (2 vCPU, 1GB RAM, 50GB)           │    │
│  │  • Google Cloud Free (e2-micro, limited)                    │    │
│  └────────────────────────────────────────────────────────────┘    │
│                                                                      │
│  SUPABASE (FREE TIER - Sangat Cukup untuk MVP & Production!)       │
│  ┌────────────────────────────────────────────────────────────┐    │
│  │  Free Tier Limits:                                          │    │
│  │  • Database : 500 MB                                        │    │
│  │  • Storage  : 1 GB                                          │    │
│  │  • Bandwidth: 5 GB                                          │    │
│  │  • Realtime : 200 concurrent connections                    │    │
│  │  • Edge Functions: 500K invocations/month                   │    │
│  │  • Auth: Unlimited users                                    │    │
│  │  • ✅ GRATIS SELAMANYA (tidak perlu upgrade)                │    │
│  │                                                              │    │
│  │  Pro Plan ($25/month) - OPSIONAL jika butuh:                │    │
│  │  • Database : 8 GB                                          │    │
│  │  • Storage  : 100 GB                                        │    │
│  │  • Daily backups                                            │    │
│  └────────────────────────────────────────────────────────────┘    │
│                                                                      │
│  REDIS (Upstash FREE TIER - Cukup untuk Production!)               │
│  ┌────────────────────────────────────────────────────────────┐    │
│  │  Upstash Free Tier:                                         │    │
│  │  • 10,000 commands/day                                      │    │
│  │  • 256 MB data                                              │    │
│  │  • ✅ GRATIS SELAMANYA                                      │    │
│  │                                                              │    │
│  │  Alternatif: Self-hosted Redis di VPS (included)            │    │
│  └────────────────────────────────────────────────────────────┘    │
│                                                                      │
│  TELEGRAM PREMIUM (Worker Account):                                 │
│  ┌────────────────────────────────────────────────────────────┐    │
│  │  Regular Account : Max 2 GB per file (GRATIS)               │    │
│  │  Premium Account : Max 4 GB per file (~$5/bulan)            │    │
│  │                                                              │    │
│  │  → Premium OPSIONAL, hanya jika butuh upload > 2GB          │    │
│  └────────────────────────────────────────────────────────────┘    │
│                                                                      │
└─────────────────────────────────────────────────────────────────────┘

DETAILED COST BREAKDOWN:
━━━━━━━━━━━━━━━━━━━━━━━

┌─────────────────────────────────────────────────────────────────────┐
│  💰 SCENARIO 1: FULL FREE STACK (MVP & Small Production)           │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  ┌────────────────────┬──────────────┬────────────────────────┐    │
│  │  Service           │  Cost        │  Notes                 │    │
│  ├────────────────────┼──────────────┼────────────────────────┤    │
│  │  Vercel (Frontend) │  $0          │  Free tier, unlimited  │    │
│  │  Cloudflare Pages  │  $0          │  Alternative to Vercel │    │
│  │  Supabase          │  $0          │  Free tier, 500MB DB   │    │
│  │  Upstash Redis     │  $0          │  Free tier, 10K cmd/day│    │
│  │  Telegram API      │  $0          │  Free forever          │    │
│  │  Telegram Premium  │  $0          │  Optional (2GB limit)  │    │
│  ├────────────────────┼──────────────┼────────────────────────┤    │
│  │  VPS (Worker)      │  $5-6/bulan  │  Minimum requirement   │    │
│  │  → Vultr           │  $6/bulan    │  1 vCPU, 1GB RAM, 25GB │    │
│  │  → DigitalOcean    │  $6/bulan    │  1 vCPU, 1GB RAM, 25GB │    │
│  │  → Contabo         │  $5/bulan    │  Budget option         │    │
│  │  → Oracle Cloud    │  $0          │  Free tier (limited)   │    │
│  ├────────────────────┼──────────────┼────────────────────────┤    │
│  │  TOTAL             │  $5-6/bulan  │  Only VPS cost! 🎉     │    │
│  └────────────────────┴──────────────┴────────────────────────┘    │
│                                                                      │
│  ⭐ Dengan $5-6/bulan sudah bisa production!                        │
│                                                                      │
└─────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────┐
│  💰 SCENARIO 2: PRODUCTION SCALE (High Volume)                      │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  ┌────────────────────┬──────────────┬────────────────────────┐    │
│  │  Service           │  Cost        │  Notes                 │    │
│  ├────────────────────┼──────────────┼────────────────────────┤    │
│  │  Vercel (Frontend) │  $0          │  Still free!           │    │
│  │  Supabase          │  $0          │  Still free tier OK    │    │
│  │  Upstash Redis     │  $0          │  Still free tier OK    │    │
│  │  Telegram API      │  $0          │  Free forever          │    │
│  ├────────────────────┼──────────────┼────────────────────────┤    │
│  │  VPS (Worker)      │  $12-24/bln  │  Upgraded for storage  │    │
│  │  → 2 vCPU, 4GB RAM │              │  50-80GB SSD needed    │    │
│  │  → Faster network  │              │  For video processing  │    │
│  ├────────────────────┼──────────────┼────────────────────────┤    │
│  │  Telegram Premium  │  ~$5/bulan   │  If need 4GB uploads   │    │
│  ├────────────────────┼──────────────┼────────────────────────┤    │
│  │  TOTAL             │  $12-29/bln  │  Most is just VPS!     │    │
│  └────────────────────┴──────────────┴────────────────────────┘    │
│                                                                      │
└─────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────┐
│  💰 SCENARIO 3: ENTERPRISE (Optional Upgrades)                      │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  Upgrade ini OPSIONAL, hanya jika:                                  │
│  • Database > 500MB (sangat jarang)                                 │
│  • Concurrent users > 200                                           │
│  • Need daily backups                                               │
│                                                                      │
│  ┌────────────────────┬──────────────┬────────────────────────┐    │
│  │  Service           │  Cost        │  Upgrade Reason        │    │
│  ├────────────────────┼──────────────┼────────────────────────┤    │
│  │  Supabase Pro      │  $25/bulan   │  8GB DB, backups       │    │
│  │  Upstash Pay-Go    │  $0.2/100K   │  If >10K commands/day  │    │
│  │  VPS (Bigger)      │  $24-48/bln  │  4 vCPU, 8GB RAM       │    │
│  ├────────────────────┼──────────────┼────────────────────────┤    │
│  │  TOTAL             │  $50-75/bln  │  Only if really needed │    │
│  └────────────────────┴──────────────┴────────────────────────┘    │
│                                                                      │
└─────────────────────────────────────────────────────────────────────┘

SUMMARY - BIAYA SEBENARNYA:
━━━━━━━━━━━━━━━━━━━━━━━━━━

┌─────────────────────────────────────────────────────────────────────┐
│                                                                      │
│  🆓 YANG GRATIS SELAMANYA:                                          │
│  ├─ Vercel / Cloudflare Pages (Frontend)                           │
│  ├─ Supabase Free Tier (Database + Auth + Realtime)                │
│  ├─ Upstash Free Tier (Redis)                                      │
│  └─ Telegram API                                                    │
│                                                                      │
│  💵 SATU-SATUNYA BIAYA WAJIB:                                       │
│  └─ VPS untuk Worker = $5-12/bulan                                 │
│     (Karena butuh persistent storage & FFmpeg)                      │
│                                                                      │
│  📊 ESTIMASI REALISTIS:                                             │
│  ├─ MVP/Testing     : $0 (pakai Oracle Cloud free tier)            │
│  ├─ Small Production: $5-6/bulan (VPS murah)                       │
│  ├─ Medium Scale    : $12-24/bulan (VPS lebih besar)               │
│  └─ High Volume     : $24-50/bulan (VPS + optional upgrades)       │
│                                                                      │
└─────────────────────────────────────────────────────────────────────┘
```

### 6.5 Folder Structure (Modern Monorepo)

```
moviestream/
├── 📁 apps/
│   │
│   ├── 📁 web/                          # Next.js Frontend
│   │   ├── 📁 src/
│   │   │   ├── 📁 app/                  # App Router pages
│   │   │   │   ├── 📄 layout.tsx
│   │   │   │   ├── 📄 page.tsx          # Landing page
│   │   │   │   ├── 📁 (auth)/
│   │   │   │   │   ├── 📄 login/page.tsx
│   │   │   │   │   └── 📄 callback/page.tsx
│   │   │   │   ├── 📁 dashboard/
│   │   │   │   │   ├── 📄 page.tsx      # Main dashboard
│   │   │   │   │   ├── 📄 layout.tsx
│   │   │   │   │   └── 📁 _components/
│   │   │   │   ├── 📁 mirror/
│   │   │   │   │   ├── 📄 page.tsx      # Mirror management
│   │   │   │   │   └── 📄 [jobId]/page.tsx
│   │   │   │   ├── 📁 download/
│   │   │   │   │   └── 📄 page.tsx      # URL download
│   │   │   │   ├── 📁 sync/
│   │   │   │   │   └── 📄 page.tsx      # Auto-sync rules
│   │   │   │   ├── 📁 history/
│   │   │   │   │   └── 📄 page.tsx      # Download history
│   │   │   │   └── 📁 settings/
│   │   │   │       └── 📄 page.tsx      # User settings
│   │   │   │
│   │   │   ├── 📁 components/           # Shared components
│   │   │   │   ├── 📁 ui/               # shadcn/ui components
│   │   │   │   │   ├── 📄 button.tsx
│   │   │   │   │   ├── 📄 card.tsx
│   │   │   │   │   ├── 📄 dialog.tsx
│   │   │   │   │   ├── 📄 input.tsx
│   │   │   │   │   ├── 📄 progress.tsx
│   │   │   │   │   └── 📄 ...
│   │   │   │   ├── 📄 navbar.tsx
│   │   │   │   ├── 📄 sidebar.tsx
│   │   │   │   ├── 📄 mirror-card.tsx
│   │   │   │   ├── 📄 progress-bar.tsx
│   │   │   │   ├── 📄 queue-list.tsx
│   │   │   │   └── 📄 channel-picker.tsx
│   │   │   │
│   │   │   ├── 📁 lib/                  # Utilities
│   │   │   │   ├── 📄 supabase/
│   │   │   │   │   ├── 📄 client.ts     # Browser client
│   │   │   │   │   ├── 📄 server.ts     # Server client
│   │   │   │   │   └── 📄 middleware.ts
│   │   │   │   ├── 📄 api.ts            # FastAPI client
│   │   │   │   ├── 📄 utils.ts
│   │   │   │   └── 📄 constants.ts
│   │   │   │
│   │   │   ├── 📁 hooks/                # Custom hooks
│   │   │   │   ├── 📄 use-mirror.ts
│   │   │   │   ├── 📄 use-realtime.ts
│   │   │   │   └── 📄 use-auth.ts
│   │   │   │
│   │   │   ├── 📁 store/                # Zustand stores
│   │   │   │   ├── 📄 queue-store.ts
│   │   │   │   └── 📄 settings-store.ts
│   │   │   │
│   │   │   └── 📁 types/                # TypeScript types
│   │   │       ├── 📄 mirror.ts
│   │   │       ├── 📄 download.ts
│   │   │       └── 📄 supabase.ts       # Generated types
│   │   │
│   │   ├── 📄 next.config.js
│   │   ├── 📄 tailwind.config.js
│   │   ├── 📄 tsconfig.json
│   │   ├── 📄 package.json
│   │   └── 📄 .env.local
│   │
│   ├── 📁 api/                          # FastAPI Backend
│   │   ├── 📁 app/
│   │   │   ├── 📄 __init__.py
│   │   │   ├── 📄 main.py               # FastAPI app entry
│   │   │   ├── 📄 config.py             # Settings/Config
│   │   │   │
│   │   │   ├── 📁 api/                  # API Routes
│   │   │   │   ├── 📄 __init__.py
│   │   │   │   ├── 📁 v1/
│   │   │   │   │   ├── 📄 __init__.py
│   │   │   │   │   ├── 📄 mirror.py     # /api/v1/mirror/*
│   │   │   │   │   ├── 📄 download.py   # /api/v1/download/*
│   │   │   │   │   ├── 📄 sync.py       # /api/v1/sync/*
│   │   │   │   │   ├── 📄 queue.py      # /api/v1/queue/*
│   │   │   │   │   ├── 📄 channel.py    # /api/v1/channel/*
│   │   │   │   │   └── 📄 stats.py      # /api/v1/stats/*
│   │   │   │   └── 📄 deps.py           # Dependencies
│   │   │   │
│   │   │   ├── 📁 core/                 # Core modules
│   │   │   │   ├── 📄 __init__.py
│   │   │   │   ├── 📄 security.py       # Auth & JWT
│   │   │   │   ├── 📄 supabase.py       # Supabase client
│   │   │   │   └── 📄 exceptions.py     # Custom exceptions
│   │   │   │
│   │   │   ├── 📁 schemas/              # Pydantic schemas
│   │   │   │   ├── 📄 __init__.py
│   │   │   │   ├── 📄 mirror.py
│   │   │   │   ├── 📄 download.py
│   │   │   │   ├── 📄 sync.py
│   │   │   │   └── 📄 response.py
│   │   │   │
│   │   │   ├── 📁 services/             # Business logic
│   │   │   │   ├── 📄 __init__.py
│   │   │   │   ├── 📄 mirror_service.py
│   │   │   │   ├── 📄 queue_service.py
│   │   │   │   └── 📄 channel_service.py
│   │   │   │
│   │   │   └── 📁 tasks/                # Celery tasks
│   │   │       ├── 📄 __init__.py
│   │   │       ├── 📄 celery_app.py     # Celery config
│   │   │       └── 📄 mirror_tasks.py   # Task definitions
│   │   │
│   │   ├── 📄 requirements.txt
│   │   ├── 📄 Dockerfile
│   │   └── 📄 .env
│   │
│   └── 📁 worker/                       # Pyrogram Worker
│       ├── 📁 src/
│       │   ├── 📄 __init__.py
│       │   ├── 📄 main.py               # Worker entry point
│       │   ├── 📄 config.py             # Settings
│       │   │
│       │   ├── 📁 services/
│       │   │   ├── 📄 __init__.py
│       │   │   ├── 📄 telegram_service.py   # Pyrogram client
│       │   │   ├── 📄 downloader.py         # Download logic
│       │   │   ├── 📄 uploader.py           # Upload logic
│       │   │   ├── 📄 ytdlp_service.py      # External downloads
│       │   │   └── 📄 supabase_service.py   # DB updates
│       │   │
│       │   ├── 📁 handlers/
│       │   │   ├── 📄 __init__.py
│       │   │   ├── 📄 mirror_handler.py
│       │   │   ├── 📄 download_handler.py
│       │   │   └── 📄 bot_commands.py       # Telegram bot commands
│       │   │
│       │   ├── 📁 utils/
│       │   │   ├── 📄 __init__.py
│       │   │   ├── 📄 anti_ban.py           # Rate limiting
│       │   │   ├── 📄 disk_manager.py       # Disk cleanup
│       │   │   ├── 📄 progress.py           # Progress tracking
│       │   │   └── 📄 ffmpeg.py             # Video processing
│       │   │
│       │   └── 📁 tasks/
│       │       ├── 📄 __init__.py
│       │       ├── 📄 celery_worker.py      # Celery consumer
│       │       └── 📄 task_handlers.py      # Task processing
│       │
│       ├── 📄 requirements.txt
│       ├── 📄 Dockerfile
│       └── 📄 .env
│
├── 📁 packages/                         # Shared packages (optional)
│   └── 📁 shared-types/
│       └── 📄 index.ts
│
├── 📁 supabase/                         # Supabase config
│   ├── 📁 migrations/                   # Database migrations
│   │   ├── 📄 20260201000000_init.sql
│   │   └── 📄 20260201000001_rls.sql
│   ├── 📁 functions/                    # Edge Functions (optional)
│   └── 📄 config.toml
│
├── 📁 docker/                           # Docker configs
│   ├── 📄 docker-compose.yml
│   ├── 📄 docker-compose.dev.yml
│   └── 📄 docker-compose.prod.yml
│
├── 📁 docs/
│   ├── 📄 PRD.md
│   ├── 📄 API.md
│   └── 📄 SETUP.md
│
├── 📄 .gitignore
├── 📄 README.md
└── 📄 turbo.json                        # Turborepo config (optional)
```

### 6.6 Database Schema (Supabase/PostgreSQL)

```sql
-- ═══════════════════════════════════════════════════════════════════
-- DATABASE SCHEMA - Moviestream Bot
-- ═══════════════════════════════════════════════════════════════════

-- ┌─────────────────────────────────────────────────────────────────┐
-- │ TABLE: auth_users (Whitelist User Management)                   │
-- └─────────────────────────────────────────────────────────────────┘
CREATE TABLE auth_users (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id         BIGINT UNIQUE NOT NULL,          -- Telegram user ID
    username        VARCHAR(255),                     -- @username
    full_name       VARCHAR(255),                     -- Display name
    role            VARCHAR(50) DEFAULT 'user',       -- 'admin', 'user'
    is_active       BOOLEAN DEFAULT TRUE,
    max_concurrent  INTEGER DEFAULT 2,                -- Max concurrent tasks
    daily_limit     INTEGER DEFAULT 50,               -- Daily download limit
    created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_active     TIMESTAMP
);

-- ┌─────────────────────────────────────────────────────────────────┐
-- │ TABLE: mirror_history (Track Mirrored Messages)                 │
-- └─────────────────────────────────────────────────────────────────┘
CREATE TABLE mirror_history (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    source_channel_id   BIGINT NOT NULL,              -- Source channel ID
    source_message_id   BIGINT NOT NULL,              -- Original message ID
    target_channel_id   BIGINT NOT NULL,              -- Target channel ID
    target_message_id   BIGINT,                       -- New message ID (after upload)
    media_group_id      VARCHAR(255),                 -- For album/media group
    file_unique_id      VARCHAR(255),                 -- Telegram file unique ID
    file_hash           VARCHAR(64),                  -- SHA256 hash for dedup
    file_size           BIGINT,                       -- File size in bytes
    file_type           VARCHAR(50),                  -- 'video', 'document', 'photo'
    status              VARCHAR(50) DEFAULT 'pending', -- 'pending', 'success', 'failed', 'skipped'
    error_message       TEXT,                         -- Error details if failed
    created_at          TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completed_at        TIMESTAMP,
    
    -- Prevent duplicate mirrors
    UNIQUE(source_channel_id, source_message_id, target_channel_id)
);

-- Index untuk fast lookup
CREATE INDEX idx_mirror_source ON mirror_history(source_channel_id, source_message_id);
CREATE INDEX idx_mirror_file ON mirror_history(file_unique_id);
CREATE INDEX idx_mirror_hash ON mirror_history(file_hash);
CREATE INDEX idx_mirror_group ON mirror_history(media_group_id);

-- ┌─────────────────────────────────────────────────────────────────┐
-- │ TABLE: sync_rules (Auto-Sync Configuration)                     │
-- └─────────────────────────────────────────────────────────────────┘
CREATE TABLE sync_rules (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id             BIGINT NOT NULL,              -- Who created this rule
    source_channel_id   BIGINT NOT NULL,
    source_channel_name VARCHAR(255),
    target_channel_id   BIGINT NOT NULL,
    target_channel_name VARCHAR(255),
    is_active           BOOLEAN DEFAULT TRUE,
    is_paused           BOOLEAN DEFAULT FALSE,
    
    -- Filters
    media_filter        VARCHAR(50) DEFAULT 'video',  -- 'video', 'all', 'video+photo', 'document'
    keyword_filter      TEXT,                         -- JSON array of keywords
    min_duration        INTEGER DEFAULT 0,            -- Minimum video duration (seconds)
    max_duration        INTEGER DEFAULT 0,            -- Max duration (0 = no limit)
    skip_forwarded      BOOLEAN DEFAULT FALSE,
    
    -- Caption settings
    preserve_caption    BOOLEAN DEFAULT TRUE,
    caption_prefix      TEXT,
    caption_suffix      TEXT,
    remove_links        BOOLEAN DEFAULT FALSE,
    
    -- Stats
    total_synced        INTEGER DEFAULT 0,
    last_synced_at      TIMESTAMP,
    last_message_id     BIGINT,                       -- Last processed message ID
    
    created_at          TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at          TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (user_id) REFERENCES auth_users(user_id)
);

-- ┌─────────────────────────────────────────────────────────────────┐
-- │ TABLE: mirror_jobs (Active Mirror Tasks)                        │
-- └─────────────────────────────────────────────────────────────────┘
CREATE TABLE mirror_jobs (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id             BIGINT NOT NULL,
    source_channel_id   BIGINT NOT NULL,
    target_channel_id   BIGINT NOT NULL,
    job_type            VARCHAR(50),                  -- 'full', 'last_n', 'date_range'
    status              VARCHAR(50) DEFAULT 'queued', -- 'queued', 'running', 'paused', 'completed', 'failed', 'cancelled'
    
    -- Progress tracking
    total_messages      INTEGER DEFAULT 0,
    processed_count     INTEGER DEFAULT 0,
    success_count       INTEGER DEFAULT 0,
    failed_count        INTEGER DEFAULT 0,
    skipped_count       INTEGER DEFAULT 0,
    
    -- Job parameters
    last_n              INTEGER,                      -- For --last N
    from_date           TIMESTAMP,                    -- For --from DATE
    to_date             TIMESTAMP,                    -- For --to DATE
    current_offset      INTEGER DEFAULT 0,            -- Resume position
    
    -- Timing
    started_at          TIMESTAMP,
    completed_at        TIMESTAMP,
    estimated_finish    TIMESTAMP,
    
    created_at          TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (user_id) REFERENCES auth_users(user_id)
);

-- ┌─────────────────────────────────────────────────────────────────┐
-- │ TABLE: download_history (External URL Downloads)                │
-- └─────────────────────────────────────────────────────────────────┘
CREATE TABLE download_history (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id         BIGINT NOT NULL,
    url             TEXT NOT NULL,
    platform        VARCHAR(50),                      -- 'youtube', 'tiktok', etc.
    title           VARCHAR(500),
    file_path       VARCHAR(500),
    file_size       BIGINT,
    duration        INTEGER,                          -- seconds
    quality         VARCHAR(20),                      -- '720p', '1080p'
    status          VARCHAR(50) DEFAULT 'pending',
    target_channel  BIGINT,
    target_message_id BIGINT,
    error_message   TEXT,
    created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completed_at    TIMESTAMP,
    
    FOREIGN KEY (user_id) REFERENCES auth_users(user_id)
);

-- ┌─────────────────────────────────────────────────────────────────┐
-- │ TABLE: user_settings (Per-User Configuration)                   │
-- └─────────────────────────────────────────────────────────────────┘
CREATE TABLE user_settings (
    user_id             BIGINT PRIMARY KEY,
    default_target      BIGINT,                       -- Default upload channel
    default_quality     VARCHAR(20) DEFAULT '720',
    session_string      TEXT,                         -- Encrypted user session (Mode 2)
    notify_on_complete  BOOLEAN DEFAULT TRUE,
    notify_on_error     BOOLEAN DEFAULT TRUE,
    created_at          TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at          TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (user_id) REFERENCES auth_users(user_id)
);

-- ┌─────────────────────────────────────────────────────────────────┐
-- │ TABLE: bot_stats (Global Statistics)                            │
-- └─────────────────────────────────────────────────────────────────┘
CREATE TABLE bot_stats (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    date                DATE UNIQUE NOT NULL,
    total_downloads     INTEGER DEFAULT 0,
    total_uploads       INTEGER DEFAULT 0,
    total_mirrors       INTEGER DEFAULT 0,
    total_data_gb       REAL DEFAULT 0,               -- Total data processed (GB)
    active_users        INTEGER DEFAULT 0,
    errors_count        INTEGER DEFAULT 0
);
```

### 6.6 Entity Relationship Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│                    ENTITY RELATIONSHIP DIAGRAM                       │
└─────────────────────────────────────────────────────────────────────┘

┌──────────────┐       1:N        ┌──────────────────┐
│  auth_users  │─────────────────▶│   sync_rules     │
│              │                  │                  │
│ • user_id PK │                  │ • user_id FK     │
│ • username   │                  │ • source_channel │
│ • role       │                  │ • target_channel │
│ • is_active  │                  │ • media_filter   │
└──────┬───────┘                  └──────────────────┘
       │
       │ 1:N
       ▼
┌──────────────────┐              ┌──────────────────┐
│   mirror_jobs    │              │  mirror_history  │
│                  │              │                  │
│ • user_id FK     │              │ • source_msg_id  │
│ • source_channel │──────────────│ • target_msg_id  │
│ • target_channel │   references │ • file_unique_id │
│ • status         │              │ • media_group_id │
│ • progress       │              │ • status         │
└──────────────────┘              └──────────────────┘
       │
       │ 1:N
       ▼
┌──────────────────┐              ┌──────────────────┐
│ download_history │              │  user_settings   │
│                  │              │                  │
│ • user_id FK     │              │ • user_id PK/FK  │
│ • url            │              │ • default_target │
│ • platform       │              │ • session_string │
│ • status         │              │ • preferences    │
└──────────────────┘              └──────────────────┘
```

---

## 7. 🔄 User Flow

### 7.1 Basic Download & Upload Flow (External URL)

```
┌─────────┐     ┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│  User   │────▶│ Send /auto  │────▶│  Download   │────▶│   Upload    │
│         │     │   <url>     │     │   Video     │     │  to Channel │
└─────────┘     └─────────────┘     └─────────────┘     └──────┬──────┘
                                                               │
     ┌─────────────────────────────────────────────────────────┘
     │
     ▼
┌─────────────────┐
│ Send Success    │
│ Notification    │
└─────────────────┘
```

### 7.2 Channel Mirroring Flow (Telegram → Telegram)

```
┌─────────┐     ┌───────────────────────────┐     ┌─────────────────┐
│  User   │────▶│ /mirror @sourceChannel    │────▶│  Fetch Video    │
│         │     │         @targetChannel    │     │  List from      │
└─────────┘     └───────────────────────────┘     │  Source Channel │
                                                  └────────┬────────┘
                                                           │
     ┌─────────────────────────────────────────────────────┘
     │
     ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    MIRRORING PROCESS                                 │
│                                                                      │
│  ┌──────────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐     │
│  │ Video 1  │───▶│ Download │───▶│  Upload  │───▶│  Done ✓  │     │
│  └──────────┘    └──────────┘    │ to CH B  │    └──────────┘     │
│                                  └──────────┘                       │
│  ┌──────────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐     │
│  │ Video 2  │───▶│ Download │───▶│  Upload  │───▶│  Done ✓  │     │
│  └──────────┘    └──────────┘    │ to CH B  │    └──────────┘     │
│                                  └──────────┘                       │
│  ┌──────────┐                                                       │
│  │ Video N  │───▶ ...                                              │
│  └──────────┘                                                       │
│                                                                      │
│  Progress: [████████████░░░░░░░░] 60% (120/200 videos)             │
└─────────────────────────────────────────────────────────────────────┘
                                                           │
     ┌─────────────────────────────────────────────────────┘
     │
     ▼
┌─────────────────────────────────────────────┐
│ ✅ Mirror Complete!                          │
│ 📊 200 videos copied from @chA to @chB      │
│ ⏱️ Total time: 2 hours 15 minutes           │
└─────────────────────────────────────────────┘
```

### 7.3 Real-time Auto-Sync Flow

```
┌─────────────────────────────────────────────────────────────────────┐
│                         AUTO-SYNC MODE                               │
└─────────────────────────────────────────────────────────────────────┘

User sets up: /syncadd @sourceChannel @targetChannel

         SOURCE CHANNEL                          TARGET CHANNEL
        ┌─────────────┐                         ┌─────────────┐
        │  @source_ch │                         │  @target_ch │
        │             │                         │             │
        │ ┌─────────┐ │                         │ ┌─────────┐ │
        │ │New Video│ │  ──── Bot Detects ────▶ │ │New Video│ │
        │ │ Posted! │ │       & Copies          │ │ Copied! │ │
        │ └─────────┘ │                         │ └─────────┘ │
        │             │                         │             │
        └─────────────┘                         └─────────────┘
               │                                       │
               │         ┌───────────────┐            │
               └────────▶│  BOT RUNNING  │◀───────────┘
                         │  24/7 SYNC    │
                         │               │
                         │ • Monitoring  │
                         │ • Auto-copy   │
                         │ • Logging     │
                         └───────────────┘
```

### 7.4 Detailed Mirror Flow

```
User                          Bot                      Telegram API
  │                            │                            │
  │ /mirror @chA @chB          │                            │
  │ ──────────────────────────▶│                            │
  │                            │                            │
  │                            │  Get channel info @chA     │
  │                            │ ──────────────────────────▶│
  │                            │                            │
  │                            │  Channel: 500 videos       │
  │                            │ ◀──────────────────────────│
  │                            │                            │
  │  "📊 Found 500 videos      │                            │
  │   in @chA. Start mirror?"  │                            │
  │  [Yes] [No] [Last 100]     │                            │
  │ ◀──────────────────────────│                            │
  │                            │                            │
  │  [Yes]                     │                            │
  │ ──────────────────────────▶│                            │
  │                            │                            │
  │  "⏳ Starting mirror...    │                            │
  │   Progress: 0/500"         │                            │
  │ ◀──────────────────────────│                            │
  │                            │                            │
  │                            │  Iterate messages          │
  │                            │ ──────────────────────────▶│
  │                            │                            │
  │                            │  Download video 1          │
  │                            │ ◀──────────────────────────│
  │                            │                            │
  │                            │  Upload to @chB            │
  │                            │ ──────────────────────────▶│
  │                            │                            │
  │  "Progress: 1/500 ✓"       │                            │
  │ ◀──────────────────────────│                            │
  │                            │                            │
  │        ... (repeat for all videos) ...                  │
  │                            │                            │
  │  "✅ Complete! 500/500     │                            │
  │   videos mirrored"         │                            │
  │ ◀──────────────────────────│                            │
```

---

## 8. 💬 Bot Commands Reference

### User Commands

| Command | Usage | Description |
|---------|-------|-------------|
| `/start` | `/start` | Memulai bot, menampilkan welcome message |
| `/help` | `/help` | Menampilkan daftar command |
| `/download` | `/download <url>` | Download video tanpa upload |
| `/upload` | `/upload` | Upload video terakhir ke channel |
| `/auto` | `/auto <url>` | Download dan langsung upload |
| `/queue` | `/queue` | Melihat antrian proses |
| `/cancel` | `/cancel` atau `/cancel <id>` | Batalkan proses |
| `/status` | `/status` | Cek status bot |

### Admin Commands

| Command | Usage | Description |
|---------|-------|-------------|
| `/setchannel` | `/setchannel @channelname` | Set target channel |
| `/setquality` | `/setquality 720` | Set default quality |
| `/adduser` | `/adduser <user_id>` | Tambah user ke whitelist |
| `/removeuser` | `/removeuser <user_id>` | Hapus user dari whitelist |
| `/stats` | `/stats` | Statistik penggunaan |
| `/broadcast` | `/broadcast <message>` | Kirim pesan ke semua user |

### Mirror Commands (Channel to Channel)

| Command | Usage | Description |
|---------|-------|-------------|
| `/mirror` | `/mirror @source @target` | Mirror semua video dari source ke target |
| `/mirror` | `/mirror @source @target --last 50` | Mirror 50 video terakhir |
| `/mirror` | `/mirror @source @target --from 2026-01-01` | Mirror dari tanggal tertentu |
| `/syncadd` | `/syncadd @source @target` | Setup real-time auto-sync |
| `/synclist` | `/synclist` | Lihat semua active sync |
| `/syncremove` | `/syncremove <id>` | Hapus sync rule |
| `/syncpause` | `/syncpause <id>` | Pause sync sementara |
| `/syncresume` | `/syncresume <id>` | Resume sync |
| `/previewch` | `/previewch @channel` | Preview channel (jumlah video, dll) |
| `/mirrorstatus` | `/mirrorstatus` | Lihat progress mirror aktif |
| `/mirrorcancel` | `/mirrorcancel <id>` | Cancel mirror yang sedang berjalan |

### Interactive Mirror Setup (Inline Buttons)

```
┌─────────────────────────────────────────────────────────────────────┐
│                    INTERACTIVE MIRROR FLOW                           │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  User: /mirror @sourceChannel @targetChannel                        │
│                                                                      │
│  Bot Response:                                                       │
│  ┌────────────────────────────────────────────────────────────┐    │
│  │  📊 Channel Preview: @sourceChannel                         │    │
│  │                                                              │    │
│  │  📹 Videos: 1,234                                           │    │
│  │  📄 Documents: 56                                           │    │
│  │  🖼️ Photos: 789                                             │    │
│  │  📅 Oldest: Jan 2024                                        │    │
│  │  📅 Newest: Feb 2026                                        │    │
│  │                                                              │    │
│  │  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━                   │    │
│  │  What do you want to copy?                                  │    │
│  │                                                              │    │
│  │  [📹 Videos Only]  [📹+🖼️ Video+Photo]  [📦 All Media]      │    │
│  │                                                              │    │
│  │  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━                   │    │
│  │  How many?                                                  │    │
│  │                                                              │    │
│  │  [🔄 All]  [📊 Last 100]  [📊 Last 500]  [📅 Custom Range] │    │
│  │                                                              │    │
│  │  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━                   │    │
│  │  Caption options:                                           │    │
│  │                                                              │    │
│  │  [✅ Keep Original]  [✏️ Custom Template]  [🚫 No Caption]  │    │
│  │                                                              │    │
│  │  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━                   │    │
│  │                                                              │    │
│  │  [▶️ START MIRROR]  [❌ Cancel]                             │    │
│  └────────────────────────────────────────────────────────────┘    │
│                                                                      │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 9. ⚙️ Configuration

### 9.1 Environment Variables

```env
# ═══════════════════════════════════════════════════════════════════
# MOVIESTREAM BOT - ENVIRONMENT CONFIGURATION
# ═══════════════════════════════════════════════════════════════════

# ─────────────────────────────────────────────────────────────────────
# Telegram Bot (Bot API)
# ─────────────────────────────────────────────────────────────────────
BOT_TOKEN=your_bot_token_here
ADMIN_IDS=123456789,987654321
TARGET_CHANNEL_ID=-1001234567890

# ─────────────────────────────────────────────────────────────────────
# Telegram MTProto (Pyrogram - WAJIB untuk channel mirroring)
# Dapatkan dari: https://my.telegram.org
# ─────────────────────────────────────────────────────────────────────
API_ID=your_api_id
API_HASH=your_api_hash

# Worker Account Session (Mode 1: Single Worker - RECOMMENDED)
# Generate dengan script: python scripts/generate_session.py
SESSION_STRING=your_session_string_here

# Account info (untuk logging)
WORKER_PHONE=+628xxx
WORKER_IS_PREMIUM=true      # true jika akun Premium (4GB limit)

# ─────────────────────────────────────────────────────────────────────
# Download Settings
# ─────────────────────────────────────────────────────────────────────
MAX_FILE_SIZE_MB=2000       # 2GB untuk regular, 4GB untuk Premium
DEFAULT_QUALITY=720
DOWNLOAD_PATH=./downloads
CONCURRENT_DOWNLOADS=3

# ─────────────────────────────────────────────────────────────────────
# Mirror Settings
# ─────────────────────────────────────────────────────────────────────
MIRROR_DELAY_SECONDS=5      # Delay antar upload (avoid flood)
MAX_CONCURRENT_MIRRORS=2    # Max channel yang di-mirror bersamaan
PROGRESS_UPDATE_INTERVAL=3  # Update progress setiap N detik (anti flood)

# ─────────────────────────────────────────────────────────────────────
# Disk Management (CRITICAL)
# ─────────────────────────────────────────────────────────────────────
DISK_WARNING_THRESHOLD=80   # Warning alert di 80% usage
DISK_CRITICAL_THRESHOLD=90  # Stop queue di 90% usage
AUTO_CLEANUP_INTERVAL=3600  # Cleanup setiap 1 jam (seconds)
MAX_TEMP_FILE_AGE=86400     # Hapus file > 24 jam (seconds)
DELETE_AFTER_UPLOAD=true    # Hapus file setelah upload sukses

# ─────────────────────────────────────────────────────────────────────
# Database
# ─────────────────────────────────────────────────────────────────────
DATABASE_URL=sqlite:///./data/bot.db

# ─────────────────────────────────────────────────────────────────────
# Redis (optional - untuk production)
# ─────────────────────────────────────────────────────────────────────
REDIS_URL=redis://localhost:6379/0

# ─────────────────────────────────────────────────────────────────────
# Logging
# ─────────────────────────────────────────────────────────────────────
LOG_LEVEL=INFO
LOG_FILE=./logs/bot.log
```

### 9.2 Config File (config.yaml)

```yaml
bot:
  name: "Moviestream Bot"
  version: "1.0.0"
  
download:
  supported_sites:
    - youtube.com
    - youtu.be
    - instagram.com
    - tiktok.com
    - twitter.com
    - x.com
    - facebook.com
  
  quality_options:
    - 360
    - 480
    - 720
    - 1080
  
  default_quality: 720
  max_file_size_mb: 2000
  timeout_seconds: 600

upload:
  chunk_size_mb: 50
  caption_template: |
    📹 {title}
    
    🎬 Source: {source}
    📊 Quality: {quality}p
    ⏱ Duration: {duration}
    
    🤖 @MoviestreamBot

# Channel Mirroring Settings
mirror:
  delay_between_uploads: 5        # seconds (avoid flood ban)
  max_retries: 3                  # retry on fail
  preserve_caption: true          # keep original caption
  add_source_credit: false        # add "from @source" text
  
  caption_template: |
    {original_caption}
    
  # Optional: modify caption
  caption_prefix: ""              # add text before caption
  caption_suffix: ""              # add text after caption
  remove_links: false             # remove links from caption
  
  # Filters
  min_video_duration: 0           # minimum seconds (0 = no limit)
  max_video_duration: 0           # maximum seconds (0 = no limit)
  skip_forwarded: false           # skip forwarded messages
  
  # Auto-sync settings
  auto_sync:
    enabled: true
    check_interval: 60            # seconds between checks
    
features:
  auto_thumbnail: true
  progress_updates: true
  delete_after_upload: true
```

### 9.3 FastAPI Endpoints (API Reference)

```
┌─────────────────────────────────────────────────────────────────────┐
│                     FASTAPI ENDPOINTS                                │
├─────────────────────────────────────────────────────────────────────┤
│  Base URL: https://api.moviestream.com/api/v1                       │
│  Auth: Bearer Token (Supabase JWT)                                  │
└─────────────────────────────────────────────────────────────────────┘
```

#### Mirror Endpoints

```yaml
# ═══════════════════════════════════════════════════════════════════
# MIRROR ENDPOINTS
# ═══════════════════════════════════════════════════════════════════

POST /api/v1/mirror/start
  description: Start a new mirror job
  request_body:
    source_channel: "@source_channel or -1001234567890"
    target_channel: "@target_channel or -1001234567890"
    options:
      media_type: "video" | "all" | "video+photo"
      limit: 100  # optional, null = all
      from_date: "2026-01-01"  # optional
      to_date: "2026-02-01"  # optional
      preserve_caption: true
      caption_template: "{original}"
  response:
    job_id: "uuid"
    status: "queued"
    estimated_count: 500

GET /api/v1/mirror/status/{job_id}
  description: Get mirror job status
  response:
    job_id: "uuid"
    status: "running" | "completed" | "failed" | "paused"
    progress:
      total: 500
      processed: 250
      success: 245
      failed: 5
      skipped: 0
    current_video: "video_title.mp4"
    eta_minutes: 30

POST /api/v1/mirror/cancel/{job_id}
  description: Cancel a running mirror job
  response:
    success: true
    message: "Job cancelled"

POST /api/v1/mirror/pause/{job_id}
  description: Pause a running mirror job
  response:
    success: true
    can_resume: true

POST /api/v1/mirror/resume/{job_id}
  description: Resume a paused mirror job
  response:
    success: true
    resumed_from: 250

GET /api/v1/mirror/jobs
  description: List all mirror jobs for user
  query_params:
    status: "all" | "running" | "completed" | "failed"
    page: 1
    limit: 20
  response:
    jobs: [...]
    total: 50
    page: 1
```

#### Sync Endpoints (Auto-Sync Rules)

```yaml
# ═══════════════════════════════════════════════════════════════════
# SYNC ENDPOINTS (Real-time Auto-Sync)
# ═══════════════════════════════════════════════════════════════════

POST /api/v1/sync/add
  description: Create new auto-sync rule
  request_body:
    source_channel: "@source"
    target_channel: "@target"
    filters:
      media_type: "video"
      min_duration: 0
      max_duration: 0
      keywords: ["movie", "film"]  # optional
    caption:
      preserve: true
      prefix: ""
      suffix: "\n\n@MyChannel"
  response:
    rule_id: "uuid"
    status: "active"

GET /api/v1/sync/list
  description: List all sync rules
  response:
    rules: [
      {
        id: "uuid",
        source: "@source",
        target: "@target",
        status: "active",
        total_synced: 1234,
        last_sync: "2026-02-01T10:30:00Z"
      }
    ]

DELETE /api/v1/sync/{rule_id}
  description: Delete sync rule

POST /api/v1/sync/{rule_id}/pause
  description: Pause sync rule

POST /api/v1/sync/{rule_id}/resume
  description: Resume sync rule
```

#### Download Endpoints (External URLs)

```yaml
# ═══════════════════════════════════════════════════════════════════
# DOWNLOAD ENDPOINTS (External URL Download)
# ═══════════════════════════════════════════════════════════════════

POST /api/v1/download/url
  description: Download video from external URL
  request_body:
    url: "https://youtube.com/watch?v=xxx"
    quality: "720" | "1080" | "best"
    target_channel: "@channel"  # optional, auto-upload
    upload_immediately: true
  response:
    download_id: "uuid"
    status: "queued"
    platform: "youtube"
    estimated_size_mb: 150

GET /api/v1/download/status/{download_id}
  description: Get download status
  response:
    download_id: "uuid"
    status: "downloading" | "uploading" | "completed" | "failed"
    progress: 75
    speed_mbps: 10.5
    eta_seconds: 30

GET /api/v1/download/history
  description: Get download history
  query_params:
    page: 1
    limit: 20
    platform: "youtube"  # optional filter
  response:
    downloads: [...]
    total: 100
```

#### Channel Endpoints

```yaml
# ═══════════════════════════════════════════════════════════════════
# CHANNEL ENDPOINTS
# ═══════════════════════════════════════════════════════════════════

GET /api/v1/channel/preview
  description: Preview channel info before mirroring
  query_params:
    channel: "@channelname or -1001234567890"
  response:
    channel_id: -1001234567890
    title: "Channel Name"
    username: "@channelname"
    stats:
      total_videos: 500
      total_documents: 50
      total_photos: 100
      oldest_message: "2024-01-01"
      newest_message: "2026-02-01"

GET /api/v1/channel/validate
  description: Validate channel access
  query_params:
    channel: "@channelname"
  response:
    valid: true
    can_read: true
    can_write: true
    error: null
```

#### Queue & Stats Endpoints

```yaml
# ═══════════════════════════════════════════════════════════════════
# QUEUE & STATS ENDPOINTS
# ═══════════════════════════════════════════════════════════════════

GET /api/v1/queue/status
  description: Get current queue status
  response:
    queue_length: 5
    active_jobs: 2
    pending_jobs: 3
    worker_status: "healthy"
    disk_usage_percent: 45

GET /api/v1/stats/overview
  description: Get user stats overview
  response:
    total_downloads: 1234
    total_uploads: 1200
    total_mirrors: 50
    data_processed_gb: 500
    this_month:
      downloads: 100
      uploads: 95

GET /api/v1/stats/daily
  description: Get daily stats
  query_params:
    from_date: "2026-01-01"
    to_date: "2026-02-01"
  response:
    data: [
      { date: "2026-01-01", downloads: 50, uploads: 48 },
      ...
    ]
```

#### System Endpoints

```yaml
# ═══════════════════════════════════════════════════════════════════
# SYSTEM ENDPOINTS
# ═══════════════════════════════════════════════════════════════════

GET /api/v1/health
  description: Health check endpoint
  response:
    status: "healthy"
    timestamp: "2026-02-01T10:30:00Z"
    services:
      database: "connected"
      redis: "connected"
      worker: "running"
      telegram: "connected"

GET /api/v1/system/status
  description: Detailed system status (admin only)
  response:
    version: "1.0.0"
    uptime_hours: 720
    disk:
      total_gb: 100
      used_gb: 45
      free_gb: 55
      percent: 45
    memory:
      total_mb: 4096
      used_mb: 2048
    active_connections: 150
```

### 9.4 Supabase Configuration

#### Environment Variables

```env
# ═══════════════════════════════════════════════════════════════════
# SUPABASE CONFIGURATION
# ═══════════════════════════════════════════════════════════════════

# ─────────────────────────────────────────────────────────────────────
# Supabase Project (dari dashboard.supabase.com)
# ─────────────────────────────────────────────────────────────────────
NEXT_PUBLIC_SUPABASE_URL=https://xxxxx.supabase.co
NEXT_PUBLIC_SUPABASE_ANON_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...

# For server-side (FastAPI & Worker)
SUPABASE_URL=https://xxxxx.supabase.co
SUPABASE_SERVICE_ROLE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...

# ─────────────────────────────────────────────────────────────────────
# Auth Configuration
# ─────────────────────────────────────────────────────────────────────
# Supabase Auth supports:
# - Email/Password
# - Magic Link (passwordless)
# - OAuth: Google, GitHub, Discord
# Configure di Supabase Dashboard > Authentication > Providers
```

#### Supabase Migration Files

```sql
-- ═══════════════════════════════════════════════════════════════════
-- FILE: supabase/migrations/20260201000000_init.sql
-- ═══════════════════════════════════════════════════════════════════

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ┌─────────────────────────────────────────────────────────────────┐
-- │ TABLE: profiles (extends Supabase auth.users)                   │
-- └─────────────────────────────────────────────────────────────────┘
CREATE TABLE profiles (
    id UUID PRIMARY KEY REFERENCES auth.users(id) ON DELETE CASCADE,
    username TEXT UNIQUE,
    full_name TEXT,
    avatar_url TEXT,
    role TEXT DEFAULT 'user' CHECK (role IN ('admin', 'user')),
    telegram_user_id BIGINT UNIQUE,
    telegram_username TEXT,
    max_concurrent INTEGER DEFAULT 2,
    daily_limit INTEGER DEFAULT 50,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- ┌─────────────────────────────────────────────────────────────────┐
-- │ TABLE: mirror_jobs                                              │
-- └─────────────────────────────────────────────────────────────────┘
CREATE TABLE mirror_jobs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES profiles(id) ON DELETE CASCADE,
    source_channel_id BIGINT NOT NULL,
    source_channel_name TEXT,
    target_channel_id BIGINT NOT NULL,
    target_channel_name TEXT,
    job_type TEXT DEFAULT 'full',  -- 'full', 'last_n', 'date_range'
    status TEXT DEFAULT 'queued',  -- 'queued', 'running', 'paused', 'completed', 'failed', 'cancelled'
    
    -- Progress
    total_messages INTEGER DEFAULT 0,
    processed_count INTEGER DEFAULT 0,
    success_count INTEGER DEFAULT 0,
    failed_count INTEGER DEFAULT 0,
    skipped_count INTEGER DEFAULT 0,
    
    -- Parameters
    last_n INTEGER,
    from_date TIMESTAMPTZ,
    to_date TIMESTAMPTZ,
    current_offset INTEGER DEFAULT 0,
    
    -- Options
    options JSONB DEFAULT '{}',
    
    -- Timing
    started_at TIMESTAMPTZ,
    completed_at TIMESTAMPTZ,
    estimated_finish TIMESTAMPTZ,
    
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Index for real-time subscriptions
CREATE INDEX idx_mirror_jobs_user ON mirror_jobs(user_id);
CREATE INDEX idx_mirror_jobs_status ON mirror_jobs(status);

-- ┌─────────────────────────────────────────────────────────────────┐
-- │ TABLE: mirror_history                                           │
-- └─────────────────────────────────────────────────────────────────┘
CREATE TABLE mirror_history (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    job_id UUID REFERENCES mirror_jobs(id) ON DELETE CASCADE,
    source_channel_id BIGINT NOT NULL,
    source_message_id BIGINT NOT NULL,
    target_channel_id BIGINT NOT NULL,
    target_message_id BIGINT,
    media_group_id TEXT,
    file_unique_id TEXT,
    file_hash TEXT,
    file_size BIGINT,
    file_type TEXT,  -- 'video', 'document', 'photo'
    file_name TEXT,
    status TEXT DEFAULT 'pending',  -- 'pending', 'success', 'failed', 'skipped'
    error_message TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    completed_at TIMESTAMPTZ,
    
    UNIQUE(source_channel_id, source_message_id, target_channel_id)
);

CREATE INDEX idx_mirror_history_job ON mirror_history(job_id);
CREATE INDEX idx_mirror_history_file ON mirror_history(file_unique_id);

-- ┌─────────────────────────────────────────────────────────────────┐
-- │ TABLE: sync_rules                                               │
-- └─────────────────────────────────────────────────────────────────┘
CREATE TABLE sync_rules (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES profiles(id) ON DELETE CASCADE,
    source_channel_id BIGINT NOT NULL,
    source_channel_name TEXT,
    target_channel_id BIGINT NOT NULL,
    target_channel_name TEXT,
    is_active BOOLEAN DEFAULT true,
    is_paused BOOLEAN DEFAULT false,
    
    -- Filters (JSONB for flexibility)
    filters JSONB DEFAULT '{
        "media_type": "video",
        "min_duration": 0,
        "max_duration": 0,
        "skip_forwarded": false,
        "keywords": []
    }',
    
    -- Caption settings
    caption_settings JSONB DEFAULT '{
        "preserve": true,
        "prefix": "",
        "suffix": "",
        "remove_links": false
    }',
    
    -- Stats
    total_synced INTEGER DEFAULT 0,
    last_synced_at TIMESTAMPTZ,
    last_message_id BIGINT,
    
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- ┌─────────────────────────────────────────────────────────────────┐
-- │ TABLE: download_logs                                            │
-- └─────────────────────────────────────────────────────────────────┘
CREATE TABLE download_logs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES profiles(id) ON DELETE CASCADE,
    url TEXT NOT NULL,
    platform TEXT,  -- 'youtube', 'tiktok', 'instagram', etc.
    title TEXT,
    file_size BIGINT,
    duration INTEGER,  -- seconds
    quality TEXT,
    status TEXT DEFAULT 'pending',
    target_channel_id BIGINT,
    target_message_id BIGINT,
    error_message TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    completed_at TIMESTAMPTZ
);

-- ┌─────────────────────────────────────────────────────────────────┐
-- │ TABLE: user_settings                                            │
-- └─────────────────────────────────────────────────────────────────┘
CREATE TABLE user_settings (
    user_id UUID PRIMARY KEY REFERENCES profiles(id) ON DELETE CASCADE,
    default_target_channel BIGINT,
    default_quality TEXT DEFAULT '720',
    notify_on_complete BOOLEAN DEFAULT true,
    notify_on_error BOOLEAN DEFAULT true,
    settings JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- ┌─────────────────────────────────────────────────────────────────┐
-- │ RLS (Row Level Security) Policies                               │
-- └─────────────────────────────────────────────────────────────────┘

ALTER TABLE profiles ENABLE ROW LEVEL SECURITY;
ALTER TABLE mirror_jobs ENABLE ROW LEVEL SECURITY;
ALTER TABLE mirror_history ENABLE ROW LEVEL SECURITY;
ALTER TABLE sync_rules ENABLE ROW LEVEL SECURITY;
ALTER TABLE download_logs ENABLE ROW LEVEL SECURITY;
ALTER TABLE user_settings ENABLE ROW LEVEL SECURITY;

-- Users can only see their own data
CREATE POLICY "Users can view own profile" ON profiles
    FOR SELECT USING (auth.uid() = id);

CREATE POLICY "Users can update own profile" ON profiles
    FOR UPDATE USING (auth.uid() = id);

CREATE POLICY "Users can view own mirror jobs" ON mirror_jobs
    FOR SELECT USING (auth.uid() = user_id);

CREATE POLICY "Users can create mirror jobs" ON mirror_jobs
    FOR INSERT WITH CHECK (auth.uid() = user_id);

-- Similar policies for other tables...

-- ┌─────────────────────────────────────────────────────────────────┐
-- │ FUNCTIONS & TRIGGERS                                            │
-- └─────────────────────────────────────────────────────────────────┘

-- Auto-update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER update_profiles_updated_at
    BEFORE UPDATE ON profiles
    FOR EACH ROW EXECUTE FUNCTION update_updated_at();

CREATE TRIGGER update_mirror_jobs_updated_at
    BEFORE UPDATE ON mirror_jobs
    FOR EACH ROW EXECUTE FUNCTION update_updated_at();

-- Auto-create profile on user signup
CREATE OR REPLACE FUNCTION handle_new_user()
RETURNS TRIGGER AS $$
BEGIN
    INSERT INTO public.profiles (id, full_name, avatar_url)
    VALUES (
        NEW.id,
        NEW.raw_user_meta_data->>'full_name',
        NEW.raw_user_meta_data->>'avatar_url'
    );
    RETURN NEW;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

CREATE TRIGGER on_auth_user_created
    AFTER INSERT ON auth.users
    FOR EACH ROW EXECUTE FUNCTION handle_new_user();
```

### 9.5 Docker Configuration (Modern Stack)

#### Dockerfile - FastAPI

```dockerfile
# ═══════════════════════════════════════════════════════════════════
# FILE: apps/api/Dockerfile
# ═══════════════════════════════════════════════════════════════════

FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY ./app ./app

# Environment
ENV PYTHONUNBUFFERED=1
ENV PORT=8000

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

#### Dockerfile - Pyrogram Worker

```dockerfile
# ═══════════════════════════════════════════════════════════════════
# FILE: apps/worker/Dockerfile
# ═══════════════════════════════════════════════════════════════════

FROM python:3.11-slim

WORKDIR /app

# Install FFmpeg and other dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    gcc \
    libffi-dev \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY ./src ./src

# Create directories
RUN mkdir -p downloads logs

# Environment
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

# Run worker
CMD ["python", "src/main.py"]
```

#### Docker Compose (Full Stack)

```yaml
# ═══════════════════════════════════════════════════════════════════
# FILE: docker/docker-compose.yml
# ═══════════════════════════════════════════════════════════════════

version: '3.8'

services:
  # ─────────────────────────────────────────────────────────────────
  # FastAPI Backend
  # ─────────────────────────────────────────────────────────────────
  api:
    build:
      context: ../apps/api
      dockerfile: Dockerfile
    container_name: moviestream-api
    restart: unless-stopped
    ports:
      - "8000:8000"
    environment:
      - SUPABASE_URL=${SUPABASE_URL}
      - SUPABASE_SERVICE_ROLE_KEY=${SUPABASE_SERVICE_ROLE_KEY}
      - REDIS_URL=redis://redis:6379/0
      - CELERY_BROKER_URL=redis://redis:6379/0
    depends_on:
      - redis
    networks:
      - moviestream-network
    deploy:
      resources:
        limits:
          memory: 1G

  # ─────────────────────────────────────────────────────────────────
  # Pyrogram Worker (Telegram Operations)
  # ─────────────────────────────────────────────────────────────────
  worker:
    build:
      context: ../apps/worker
      dockerfile: Dockerfile
    container_name: moviestream-worker
    restart: unless-stopped
    environment:
      - SUPABASE_URL=${SUPABASE_URL}
      - SUPABASE_SERVICE_ROLE_KEY=${SUPABASE_SERVICE_ROLE_KEY}
      - REDIS_URL=redis://redis:6379/0
      - API_ID=${API_ID}
      - API_HASH=${API_HASH}
      - SESSION_STRING=${SESSION_STRING}
      - BOT_TOKEN=${BOT_TOKEN}
    volumes:
      - worker-downloads:/app/downloads
      - worker-logs:/app/logs
    depends_on:
      - redis
      - api
    networks:
      - moviestream-network
    deploy:
      resources:
        limits:
          memory: 4G
        reservations:
          memory: 1G

  # ─────────────────────────────────────────────────────────────────
  # Celery Beat (Scheduler)
  # ─────────────────────────────────────────────────────────────────
  celery-beat:
    build:
      context: ../apps/api
      dockerfile: Dockerfile
    container_name: moviestream-celery-beat
    restart: unless-stopped
    command: celery -A app.tasks.celery_app beat --loglevel=info
    environment:
      - REDIS_URL=redis://redis:6379/0
    depends_on:
      - redis
    networks:
      - moviestream-network

  # ─────────────────────────────────────────────────────────────────
  # Redis (Task Queue & Cache)
  # ─────────────────────────────────────────────────────────────────
  redis:
    image: redis:7-alpine
    container_name: moviestream-redis
    restart: unless-stopped
    command: redis-server --appendonly yes
    volumes:
      - redis-data:/data
    ports:
      - "6379:6379"
    networks:
      - moviestream-network

volumes:
  redis-data:
  worker-downloads:
  worker-logs:

networks:
  moviestream-network:
    driver: bridge
```

#### Docker Compose - Development

```yaml
# ═══════════════════════════════════════════════════════════════════
# FILE: docker/docker-compose.dev.yml
# ═══════════════════════════════════════════════════════════════════

version: '3.8'

services:
  api:
    build:
      context: ../apps/api
      dockerfile: Dockerfile
    volumes:
      - ../apps/api:/app  # Hot reload
    command: uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
    ports:
      - "8000:8000"
    environment:
      - DEBUG=true

  worker:
    build:
      context: ../apps/worker
      dockerfile: Dockerfile
    volumes:
      - ../apps/worker/src:/app/src  # Hot reload
      - ./downloads:/app/downloads
    environment:
      - DEBUG=true

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
```

---

## 10. 📊 Success Metrics (KPIs)

| Metric | Target | Measurement |
|--------|--------|-------------|
| **Download Success Rate** | > 95% | Logs analysis |
| **Upload Success Rate** | > 95% | Logs analysis |
| **Average Processing Time** | < 5 min/video | Performance monitoring |
| **Bot Uptime** | > 99% | Health checks |
| **Daily Active Users** | Track growth | Supabase Analytics |
| **Videos Processed/Day** | Track volume | Supabase Dashboard |
| **API Response Time** | < 200ms | FastAPI metrics |
| **Realtime Latency** | < 1s | Supabase Realtime |

---

## 11. 📅 Timeline & Milestones (Modern Stack)

### Phase 1: Infrastructure & Setup (Minggu 1-2)
- [ ] **Supabase Setup**
  - [ ] Create Supabase project
  - [ ] Run database migrations
  - [ ] Configure Auth providers (Google, Discord)
  - [ ] Setup RLS policies
- [ ] **Next.js Frontend**
  - [ ] Initialize Next.js 14 project
  - [ ] Setup Tailwind CSS + shadcn/ui
  - [ ] Configure Supabase client
  - [ ] Create auth pages (login/callback)
- [ ] **FastAPI Backend**
  - [ ] Initialize FastAPI project
  - [ ] Setup Supabase client
  - [ ] Configure Celery + Redis
  - [ ] Create basic endpoints structure
- [ ] **Worker Setup**
  - [ ] Initialize Pyrogram worker
  - [ ] Generate session string
  - [ ] Test Telegram connectivity

### Phase 2: Core API & Worker (Minggu 3-4)
- [ ] **FastAPI Endpoints**
  - [ ] /api/v1/mirror/* endpoints
  - [ ] /api/v1/download/* endpoints
  - [ ] /api/v1/channel/* endpoints
  - [ ] /api/v1/queue/* endpoints
- [ ] **Pyrogram Worker**
  - [ ] Download from Telegram channels
  - [ ] Upload to target channels
  - [ ] Progress tracking to Supabase
  - [ ] FloodWait handling
- [ ] **yt-dlp Integration**
  - [ ] Download from YouTube
  - [ ] Download from TikTok, Instagram
  - [ ] Quality selection

### Phase 3: Frontend Dashboard (Minggu 5-6)
- [ ] **Dashboard Pages**
  - [ ] Main dashboard (overview)
  - [ ] Mirror management page
  - [ ] Download page (URL input)
  - [ ] History page
  - [ ] Settings page
- [ ] **Components**
  - [ ] MirrorCard component
  - [ ] ProgressBar with realtime
  - [ ] QueueList component
  - [ ] ChannelPicker component
- [ ] **Realtime Features**
  - [ ] Live progress updates
  - [ ] Queue status updates
  - [ ] Notifications

### Phase 4: Advanced Features (Minggu 7-8)
- [ ] **Auto-Sync**
  - [ ] Sync rules management
  - [ ] Real-time channel watcher
  - [ ] Automatic mirroring
- [ ] **Anti-Ban System**
  - [ ] Randomized delays
  - [ ] Night mode implementation
  - [ ] Hourly rest periods
  - [ ] Human-like behavior
- [ ] **Media Group Handling**
  - [ ] Album detection
  - [ ] Batch upload for albums
- [ ] **Telegram Bot Commands** (optional)
  - [ ] /mirror, /sync commands
  - [ ] Admin commands

### Phase 5: Testing & Deployment (Minggu 9-10)
- [ ] **Testing**
  - [ ] API endpoint testing
  - [ ] Frontend E2E testing
  - [ ] Worker stress testing
  - [ ] Anti-ban testing
- [ ] **Deployment**
  - [ ] Deploy Next.js to Vercel
  - [ ] Deploy FastAPI to Railway
  - [ ] Deploy Worker to VPS (Docker)
  - [ ] Setup monitoring (Prometheus)
- [ ] **Documentation**
  - [ ] API documentation
  - [ ] User guide
  - [ ] Setup guide

### Gantt Chart (Modern Stack)

```
Minggu:  1   2   3   4   5   6   7   8   9   10
         ├───────┤
         │ Ph.1  │ Supabase + Next.js + FastAPI Setup
                 ├───────┤
                 │ Ph.2  │ Core API + Worker
                         ├───────┤
                         │ Ph.3  │ Frontend Dashboard
                                 ├───────┤
                                 │ Ph.4  │ Advanced + Anti-Ban
                                         ├───────┤
                                         │ Ph.5  │ Test & Deploy
```

### Technology Split by Phase

| Phase | Next.js | FastAPI | Worker | Supabase |
|-------|---------|---------|--------|----------|
| Ph.1  | Setup   | Setup   | Setup  | Schema + Auth |
| Ph.2  | -       | API Dev | Core   | Realtime |
| Ph.3  | Pages   | -       | -      | Queries |
| Ph.4  | UI      | Sync    | Anti-Ban | - |
| Ph.5  | Deploy  | Deploy  | Deploy | Monitor |

---

## 12. ⚠️ Risks & Mitigations

| Risk | Impact | Probability | Mitigation |
|------|--------|-------------|------------|
| **Platform API changes** | High | Medium | Gunakan yt-dlp yang aktif di-maintain |
| **Telegram file size limit (2GB)** | Medium | Medium | Video compression, quality reduction |
| **Rate limiting / Flood ban** | High | High | Delay antar upload, queue system, randomize delay |
| **Storage penuh** | Medium | Medium | Auto-cleanup setelah upload |
| **Bot banned** | High | Low | Patuhi ToS, rate limiting |
| **Copyright issues** | High | Medium | Disclaimer, user responsibility |
| **Account banned (Pyrogram)** | High | Medium | Gunakan akun khusus, patuhi limits, human-like behavior |
| **Private channel access denied** | Medium | Medium | Pastikan akun sudah join channel |
| **Large channel timeout** | Medium | High | Batch processing, resume support |
| **Anomaly detection by Telegram** | High | Medium | Night mode, randomize delay, read simulation |

---

## 13. 🔒 Security Considerations

### 13.1 User Authentication
- Whitelist system untuk membatasi akses
- Admin-only commands
- Per-user rate limiting

### 13.2 Data Protection
- Auto-delete video setelah upload
- Tidak menyimpan data sensitif
- Encrypted session storage

### 13.3 Rate Limiting
- Limit requests per user
- Cooldown antar download

### 13.4 Token Security
- Environment variables untuk credentials
- Tidak commit secrets ke repository

### 13.5 Anti-Ban & Human-Like Behavior (CRITICAL) ⭐

```
┌─────────────────────────────────────────────────────────────────────┐
│                    ANTI-BAN STRATEGY                                 │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  Telegram menggunakan AI untuk mendeteksi aktivitas bot yang        │
│  tidak wajar. Berikut strategi agar akun worker tetap aman:         │
│                                                                      │
└─────────────────────────────────────────────────────────────────────┘

#### A. SAFETY LIMITS (Batas Aman)

┌─────────────────────────────────────────────────────────────────────┐
│  DOWNLOAD/UPLOAD LIMITS                                              │
├────────────────────┬──────────────────┬─────────────────────────────┤
│  Kategori          │  Batas Maksimum  │  Rekomendasi Jeda           │
├────────────────────┼──────────────────┼─────────────────────────────┤
│  Per Menit         │  2 - 5 Video     │  20 - 30 detik per video    │
│  Per Jam           │  60 - 100 Video  │  Istirahat 10 menit / 50vid │
│  Per Hari          │  500 - 800 Video │  Jangan 24 jam nonstop      │
├────────────────────┼──────────────────┼─────────────────────────────┤
│  Video Besar       │  > 500 MB        │  Jeda 60-90 detik setelah   │
│  (High Bandwidth)  │                  │  upload selesai             │
└────────────────────┴──────────────────┴─────────────────────────────┘

⚠️  Video besar memicu flag anomali karena bandwidth intensif!

#### B. FLOODWAIT HANDLING

Telegram mengirim FloodWait error jika aktivitas terlalu cepat.
Bot HARUS mampu "tidur" sesuai instruksi server.

┌────────────────────────────────────────────────────────────┐
│  from pyrogram.errors import FloodWait                     │
│  import asyncio                                            │
│                                                            │
│  async def safe_upload(client, chat_id, video_path):       │
│      max_retries = 3                                       │
│      for attempt in range(max_retries):                    │
│          try:                                              │
│              await client.send_video(chat_id, video_path)  │
│              return True                                   │
│          except FloodWait as e:                            │
│              wait_time = e.value                           │
│              logger.warning(                               │
│                  f"FloodWait! Sleeping {wait_time}s "      │
│                  f"(attempt {attempt + 1}/{max_retries})"  │
│              )                                             │
│              await asyncio.sleep(wait_time)                │
│      return False                                          │
└────────────────────────────────────────────────────────────┘

#### C. RANDOMIZE DELAY (Jeda Acak)

❌ JANGAN gunakan delay statis (pola mudah dideteksi AI):
   await asyncio.sleep(30)  # BAD: Selalu 30 detik

✅ GUNAKAN rentang acak agar terlihat manusiawi:

┌────────────────────────────────────────────────────────────┐
│  import random                                             │
│  import asyncio                                            │
│                                                            │
│  async def human_delay(min_sec=25, max_sec=45):            │
│      """Delay acak agar terlihat seperti user manusia"""   │
│      jeda = random.uniform(min_sec, max_sec)               │
│      logger.debug(f"Human delay: {jeda:.1f}s")             │
│      await asyncio.sleep(jeda)                             │
│                                                            │
│  # Penggunaan setelah setiap video                         │
│  await download_video(msg)                                 │
│  await upload_video(target_channel, video_path)            │
│  await human_delay(25, 45)  # Random 25-45 detik           │
│                                                            │
│  # Delay lebih lama untuk video besar (>500MB)             │
│  if file_size_mb > 500:                                    │
│      await human_delay(60, 90)  # Extra delay              │
└────────────────────────────────────────────────────────────┘

#### D. HUMAN-LIKE INTERACTION

Agar bot terlihat seperti user manusia yang sedang browsing:

┌────────────────────────────────────────────────────────────┐
│  1. READ SIMULATION (Simulasi Baca Pesan)                  │
│  ─────────────────────────────────────────                 │
│  Bot sesekali menandai pesan sebagai "terbaca" sebelum     │
│  mendownload, seolah-olah user sedang scroll channel.      │
│                                                            │
│  async def simulate_reading(client, chat_id, message_id):  │
│      """Simulate user reading messages"""                  │
│      await client.read_chat_history(chat_id, message_id)   │
│      # Small delay seolah sedang membaca                   │
│      await asyncio.sleep(random.uniform(1, 3))             │
│                                                            │
│  ─────────────────────────────────────────                 │
│  2. TYPING SIMULATION (Opsional)                           │
│  ─────────────────────────────────────────                 │
│  Untuk interaksi dengan bot lain atau group.               │
│                                                            │
│  async with client.action(chat_id, "typing"):              │
│      await asyncio.sleep(random.uniform(1, 2))             │
└────────────────────────────────────────────────────────────┘

#### E. NIGHT MODE (Jam Istirahat)

Matikan proses otomatis pada jam-jam tertentu untuk
mensimulasikan waktu tidur pemilik akun.

┌────────────────────────────────────────────────────────────┐
│  from datetime import datetime                             │
│  import pytz                                               │
│                                                            │
│  # Konfigurasi                                             │
│  NIGHT_MODE_START = 2   # Jam 02:00                        │
│  NIGHT_MODE_END = 5     # Jam 05:00                        │
│  TIMEZONE = "Asia/Jakarta"                                 │
│                                                            │
│  def is_night_mode():                                      │
│      """Check if current time is in night mode"""          │
│      tz = pytz.timezone(TIMEZONE)                          │
│      current_hour = datetime.now(tz).hour                  │
│      return NIGHT_MODE_START <= current_hour < NIGHT_MODE_END │
│                                                            │
│  async def process_queue():                                │
│      while True:                                           │
│          if is_night_mode():                               │
│              logger.info("🌙 Night mode active. Sleeping...")│
│              # Hitung sisa waktu sampai night mode selesai │
│              await sleep_until_morning()                   │
│              continue                                      │
│                                                            │
│          # Proses video seperti biasa                      │
│          await process_next_video()                        │
└────────────────────────────────────────────────────────────┘

#### F. QUEUE ARCHITECTURE (Anti-Spam)

┌─────────────────────────────────────────────────────────────────────┐
│                    SAFE QUEUE ARCHITECTURE                           │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  ❌ BAD: Concurrent downloads (banyak proses bersamaan)             │
│  ┌────────────────────────────────────────────────────────────┐    │
│  │  Video 1 ──▶ Download ──▶ Upload                            │    │
│  │  Video 2 ──▶ Download ──▶ Upload    ← SPAM DETECTED!       │    │
│  │  Video 3 ──▶ Download ──▶ Upload                            │    │
│  └────────────────────────────────────────────────────────────┘    │
│                                                                      │
│  ✅ GOOD: Sequential queue (satu per satu)                          │
│  ┌────────────────────────────────────────────────────────────┐    │
│  │  Video 1 ──▶ Download ──▶ Upload ──▶ Delay (25-45s)        │    │
│  │                                           │                 │    │
│  │  Video 2 ◀────────────────────────────────┘                │    │
│  │       └──▶ Download ──▶ Upload ──▶ Delay (25-45s)          │    │
│  │                                           │                 │    │
│  │  Video 3 ◀────────────────────────────────┘                │    │
│  │       └──▶ ...                                             │    │
│  └────────────────────────────────────────────────────────────┘    │
│                                                                      │
│  STATE MANAGEMENT:                                                  │
│  • Simpan last_message_id yang sukses di database                   │
│  • Jika bot restart, lanjutkan dari posisi terakhir                │
│  • Tidak perlu scan ulang ribuan pesan lama                        │
│                                                                      │
│  DUPLICATE PREVENTION:                                              │
│  • Cek file_unique_id sebelum download                             │
│  • Cek file_hash untuk forward duplikat                            │
│  • Skip jika sudah ada di mirror_history                           │
│                                                                      │
└─────────────────────────────────────────────────────────────────────┘

#### G. HOURLY REST PERIOD

Istirahat otomatis setiap 50 video untuk menghindari deteksi.

┌────────────────────────────────────────────────────────────┐
│  VIDEOS_BEFORE_REST = 50                                   │
│  REST_DURATION_MINUTES = 10                                │
│                                                            │
│  video_count = 0                                           │
│                                                            │
│  async def process_with_rest():                            │
│      global video_count                                    │
│                                                            │
│      await process_video()                                 │
│      video_count += 1                                      │
│                                                            │
│      if video_count >= VIDEOS_BEFORE_REST:                 │
│          logger.info(                                      │
│              f"☕ Processed {video_count} videos. "        │
│              f"Resting for {REST_DURATION_MINUTES} min..." │
│          )                                                 │
│          await asyncio.sleep(REST_DURATION_MINUTES * 60)   │
│          video_count = 0                                   │
└────────────────────────────────────────────────────────────┘
```

### 13.6 Environment Variables untuk Safety

Tambahkan ke `.env`:

```env
# ─────────────────────────────────────────────────────────────────────
# Anti-Ban Safety Settings
# ─────────────────────────────────────────────────────────────────────
# Delay settings (randomized)
MIN_DELAY_SECONDS=25
MAX_DELAY_SECONDS=45
LARGE_FILE_MIN_DELAY=60      # Untuk file > 500MB
LARGE_FILE_MAX_DELAY=90
LARGE_FILE_THRESHOLD_MB=500

# Rate limits
MAX_VIDEOS_PER_MINUTE=3
MAX_VIDEOS_PER_HOUR=80
MAX_VIDEOS_PER_DAY=600
VIDEOS_BEFORE_REST=50
REST_DURATION_MINUTES=10

# Night mode (bot sleep time)
NIGHT_MODE_ENABLED=true
NIGHT_MODE_START_HOUR=2      # 02:00
NIGHT_MODE_END_HOUR=5        # 05:00
TIMEZONE=Asia/Jakarta

# Human-like behavior
SIMULATE_READ_MESSAGES=true
RANDOM_DELAY_ENABLED=true
```

---

## 14. 📝 Open Questions

1. **Hosting:** VPS provider mana yang akan digunakan? (DigitalOcean, Vultr, dll)
2. **Scaling:** Apakah perlu support multiple bot instances?
3. **Monetization:** Apakah ada rencana monetisasi? (Premium users?)
4. **Legal:** Disclaimer untuk penggunaan yang bertanggung jawab?

---

## 15. 📚 References

- [python-telegram-bot Documentation](https://python-telegram-bot.readthedocs.io/)
- [Pyrogram Documentation](https://docs.pyrogram.org/)
- [yt-dlp GitHub](https://github.com/yt-dlp/yt-dlp)
- [Telegram Bot API](https://core.telegram.org/bots/api)
- [Telegram MTProto API](https://core.telegram.org/api)
- [FFmpeg Documentation](https://ffmpeg.org/documentation.html)

---

## 16. 📋 Review Checklist Summary

Berdasarkan review, berikut item yang sudah ditambahkan:

### ✅ Modern Architecture (NEW)
| Item | Status | Section |
|------|--------|---------|
| Next.js 14 Frontend | ✅ Added | 6.1 Tech Stack |
| FastAPI Backend (Headless Controller) | ✅ Added | 6.1 Tech Stack |
| Supabase (Single Source of Truth) | ✅ Added | 6.1 Tech Stack |
| Pyrogram Worker (Heavy Lifting) | ✅ Added | 6.1 Tech Stack |
| Clean Separation of Concerns | ✅ Added | 6.1B Clean Architecture |
| System Architecture Diagram | ✅ Added | 6.1C |
| Data Flow Diagram | ✅ Added | 6.1D |
| Modern Monorepo Structure | ✅ Added | 6.5 Folder Structure |
| FastAPI Endpoints Reference | ✅ Added | 9.3 FastAPI Endpoints |
| Supabase Migration Files | ✅ Added | 9.4 Supabase Config |
| Docker Compose (Full Stack) | ✅ Added | 9.5 Docker Config |
| Realtime Progress Updates | ✅ Added | Data Flow Diagram |

### ✅ Deployment Stack
| Item | Status | Section |
|------|--------|---------|
| Vercel (Next.js) | ✅ Added | 6.4 System Requirements |
| Railway/Render (FastAPI) | ✅ Added | 6.4 System Requirements |
| VPS (Worker + FFmpeg) | ✅ Added | 6.4 System Requirements |
| Supabase Cloud | ✅ Added | 6.4 System Requirements |
| Upstash/Railway Redis | ✅ Added | 6.4 System Requirements |
| Cost Estimation | ✅ Added | 6.4 System Requirements |

### ✅ Arsitektur Teknis (Existing)
| Item | Status | Section |
|------|--------|---------|
| User Session vs Bot Session | ✅ Added | 6.2 Session Architecture |
| FFmpeg di Dockerfile | ✅ Added | 9.5 Docker Config |
| Disk Space Management (P0) | ✅ Added | F7: Disk Management |
| Telegram Premium handling | ✅ Added | 6.4 System Requirements |

### ✅ Fitur & Requirements
| Item | Status | Section |
|------|--------|---------|
| Streaming Upload (pipe) | ✅ Added | F6.1 |
| Premium Account (4GB) | ✅ Added | F5.5 + Environment |
| Media Group (Album) | ✅ Added | F6.3 + Section 5.3 |
| Progress Throttling | ✅ Added | F6.2 + Section 5.4 |

### ✅ User Flow & UI/UX
| Item | Status | Section |
|------|--------|---------|
| Progress update 3 detik | ✅ Added | 5.4 Progress Throttling |
| Interactive Setup (Buttons) | ✅ Added | Section 8 (Interactive Mirror) |

### ✅ Database Schema (Supabase)
| Item | Status | Section |
|------|--------|---------|
| profiles table (extends auth.users) | ✅ Added | 9.4 Supabase Config |
| mirror_jobs table | ✅ Added | 9.4 Supabase Config |
| mirror_history table | ✅ Added | 9.4 Supabase Config |
| sync_rules table | ✅ Added | 9.4 Supabase Config |
| download_logs table | ✅ Added | 9.4 Supabase Config |
| user_settings table | ✅ Added | 9.4 Supabase Config |
| Row Level Security (RLS) | ✅ Added | 9.4 Supabase Config |
| Auto-triggers (updated_at) | ✅ Added | 9.4 Supabase Config |
| UUID primary keys | ✅ Added | 9.4 Supabase Config |

### ✅ Anti-Ban & Safety
| Item | Status | Section |
|------|--------|---------|
| Safety Limits (per menit/jam/hari) | ✅ Added | 13.5.A Safety Limits |
| FloodWait Handling | ✅ Added | 13.5.B FloodWait Handling |
| Randomize Delay | ✅ Added | 13.5.C Randomize Delay |
| Human-Like Interaction (Read Simulation) | ✅ Added | 13.5.D Human-Like Interaction |
| Night Mode (02:00-05:00) | ✅ Added | 13.5.E Night Mode |
| Sequential Queue Architecture | ✅ Added | 13.5.F Queue Architecture |
| Hourly Rest Period (50 videos) | ✅ Added | 13.5.G Hourly Rest |
| Environment Variables untuk Safety | ✅ Added | 13.6 Environment Variables |

---

## ✅ Approval

| Role | Name | Signature | Date |
|------|------|-----------|------|
| Product Owner | _____________ | _____________ | _____________ |
| Tech Lead | _____________ | _____________ | _____________ |

---

*Dokumen ini adalah living document dan akan diupdate sesuai perkembangan project.*
