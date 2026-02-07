# Monitoring System Testing Guide

## 🚀 Quick Start - Test Full System

### Step 1: Start All Services

**Terminal 1 - API Server:**
```powershell
cd F:\Project\Moviestream\apps\api
py -m uvicorn app.main:app --reload --port 8000
```

**Terminal 2 - Celery Worker:**
```powershell
cd F:\Project\Moviestream\apps\api
py -m celery -A app.tasks.celery_app worker --loglevel=info -P solo
```

**Terminal 3 - Pyrogram Worker:**
```powershell
cd F:\Project\Moviestream\apps\worker
py -m src.main
```

**Terminal 4 - Frontend:**
```powershell
cd F:\Project\Moviestream\apps\web
npm run dev
```

---

## ✅ Validation Checklist

### 1. Check Pyrogram Worker Logs

Setelah worker start, Anda harus melihat:
```
✅ Worker initialized with ID: {uuid}
✅ Starting heartbeat service for worker {uuid}
✅ Worker monitoring and heartbeat started
✅ Listening for jobs...
```

**Setelah ~30 detik, heartbeat pertama:**
```
✅ Heartbeat sent successfully
```

---

### 2. Check API Logs

Setiap 30 detik, API harus menerima heartbeat:
```
POST /api/v1/monitoring/workers/{id}/heartbeat HTTP/1.1" 200 OK
```

**Tidak boleh ada error:**
```
❌ column telegram_workers.status does not exist  ← FIXED
❌ Object of type datetime is not JSON serializable  ← FIXED
```

---

### 3. Check Monitoring Dashboard

**URL:** http://localhost:3000/dashboard/monitoring

**Harus menampilkan:**

✅ **System Status:** Healthy (hijau)
✅ **Active Workers:** 2/2 (atau sesuai jumlah worker Anda)
✅ **Worker Cards:**
   - ✅ Worker name (Sch, Marss)
   - ✅ Status: Online (hijau)
   - ✅ CPU Usage: >0% (data real dari PC)
   - ✅ RAM Usage: >0% (data real dari PC)
   - ✅ Disk Usage: >0% (data real dari PC)
   - ✅ Uptime: counting up

✅ **Queue Metrics:**
   - ✅ Mirror Queue: 0 pending, 0 active
   - ✅ Download Queue: 0 pending, 0 active
   - ✅ Celery Queue: 0 pending, 0 active

✅ **System Health:**
   - ✅ "No Failed Tasks" (hijau)

---

### 4. Test Real Mirror Job

**Start a mirror job untuk test metrics:**

1. Go to: http://localhost:3000/dashboard/mirror
2. Fill form:
   - Source Channel: `@vidtest99bot` (atau channel test Anda)
   - Target Channel: `@your_target_channel`
   - Click "Start Mirror"

3. **Monitor changes:**
   - Worker card: `Active Tasks` harus naik jadi 1
   - CPU/RAM usage mungkin naik sedikit
   - Queue metrics: `Active` count naik

4. **Setelah job selesai:**
   - `Active Tasks` turun ke 0
   - `Completed Tasks` naik +1

---

## 🐛 Troubleshooting

### Worker tidak muncul di monitoring?
**Check:**
1. Worker ID tersimpan di database? (cek Settings page)
2. Worker logs menunjukkan "Worker monitoring and heartbeat started"?
3. Tunggu 30 detik untuk heartbeat pertama
4. Refresh browser

### CPU/RAM/Disk masih 0%?
**Check:**
1. Heartbeat service running? Cek worker logs
2. API menerima POST heartbeat? Cek API logs
3. Database `worker_health` table punya data? Query manual di Supabase

### Error "Worker ID not set"?
**Fix:**
- Worker harus connect via Settings page dulu
- Atau set `WORKER_ID` environment variable

---

## 📊 Expected Metrics (Example)

**Idle Worker:**
- CPU: 0.5-2%
- RAM: 15-25% (tergantung total RAM PC)
- Disk: 30-50% (tergantung isi disk)
- Active Tasks: 0
- Uptime: increasing

**Active Worker (processing job):**
- CPU: 5-15% (download/upload video)
- RAM: 20-35%
- Active Tasks: 1-3
- Completed Tasks: increasing

---

## 🎉 Success Criteria

System berhasil jika:
1. ✅ Semua 4 services running tanpa error
2. ✅ Workers muncul di monitoring page dengan status "Online"
3. ✅ CPU/RAM/Disk metrics update setiap 10 detik (auto-refresh)
4. ✅ Test mirror job: Active tasks count update real-time
5. ✅ No errors di API logs
6. ✅ Heartbeat terkirim setiap 30 detik

---

## 📈 Performance Optimization Status

### ✅ Completed:
- [x] FILE_REFERENCE_EXPIRED fix (retry logic)
- [x] Speed optimization (3-7s delay, was 25-45s)
- [x] Monitoring dashboard (real-time metrics)
- [x] Worker health tracking (CPU/RAM/Disk)
- [x] Queue metrics (pending/active/failed)
- [x] DLQ system (failed task tracking)

### 🔄 In Progress:
- [ ] Test mirror job end-to-end
- [ ] Validate heartbeat reliability

### 📋 Pending:
- [ ] DLQ Management UI (Priority 2)
- [ ] Real-time job progress bars (Priority 3)
- [ ] WhatsApp/Telegram notifications (Priority 4)
- [ ] Analytics dashboard (Priority 5)

---

## 🆘 Need Help?

**Check logs:**
```powershell
# API logs
Terminal 1

# Worker logs
Terminal 3

# Browser console
F12 → Console tab
```

**Database check:**
```sql
-- Worker health data
SELECT * FROM worker_health ORDER BY last_heartbeat DESC;

-- Queue metrics
SELECT * FROM queue_metrics ORDER BY measured_at DESC LIMIT 10;
```
