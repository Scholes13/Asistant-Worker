-- Migration: Add Dead Letter Queue and Monitoring Tables
-- Date: 2026-02-01

-- ============================================
-- Dead Letter Queue Table
-- ============================================
CREATE TABLE IF NOT EXISTS public.dead_letter_queue (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    
    -- Job reference
    job_id UUID REFERENCES public.mirror_jobs(id) ON DELETE CASCADE,
    user_id UUID REFERENCES auth.users(id) ON DELETE CASCADE,
    
    -- Task information
    task_name TEXT NOT NULL,
    task_args JSONB,
    task_kwargs JSONB,
    
    -- Error information
    error_type TEXT NOT NULL,
    error_message TEXT NOT NULL,
    error_traceback TEXT,
    
    -- Retry information
    retry_count INTEGER DEFAULT 0,
    max_retries INTEGER DEFAULT 3,
    last_retry_at TIMESTAMP WITH TIME ZONE,
    
    -- Status
    status TEXT NOT NULL DEFAULT 'failed', -- failed, retrying, abandoned, resolved
    resolution_note TEXT,
    
    -- Context
    worker_id TEXT,
    source_data JSONB, -- Original message/video data that failed
    
    -- Timestamps
    created_at TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc', now()),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc', now()),
    resolved_at TIMESTAMP WITH TIME ZONE
);

-- Indexes for performance
CREATE INDEX idx_dlq_job_id ON public.dead_letter_queue(job_id);
CREATE INDEX idx_dlq_user_id ON public.dead_letter_queue(user_id);
CREATE INDEX idx_dlq_status ON public.dead_letter_queue(status);
CREATE INDEX idx_dlq_created_at ON public.dead_letter_queue(created_at DESC);

-- Enable RLS
ALTER TABLE public.dead_letter_queue ENABLE ROW LEVEL SECURITY;

-- RLS Policies
CREATE POLICY "Users can view own DLQ entries" ON public.dead_letter_queue
    FOR SELECT USING (auth.uid() = user_id);

CREATE POLICY "System can insert DLQ entries" ON public.dead_letter_queue
    FOR INSERT WITH CHECK (true);

CREATE POLICY "System can update DLQ entries" ON public.dead_letter_queue
    FOR UPDATE USING (true);


-- ============================================
-- Worker Health Monitoring Table
-- ============================================
CREATE TABLE IF NOT EXISTS public.worker_health (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    
    -- Worker identification
    worker_id TEXT NOT NULL UNIQUE,
    worker_name TEXT,
    worker_version TEXT,
    
    -- System metrics
    cpu_percent DECIMAL(5, 2),
    memory_percent DECIMAL(5, 2),
    memory_used_mb BIGINT,
    memory_total_mb BIGINT,
    disk_percent DECIMAL(5, 2),
    disk_used_gb BIGINT,
    disk_total_gb BIGINT,
    
    -- Worker metrics
    active_tasks INTEGER DEFAULT 0,
    completed_tasks INTEGER DEFAULT 0,
    failed_tasks INTEGER DEFAULT 0,
    uptime_seconds BIGINT,
    
    -- Network metrics
    download_speed_mbps DECIMAL(10, 2),
    upload_speed_mbps DECIMAL(10, 2),
    
    -- Status
    status TEXT NOT NULL DEFAULT 'online', -- online, offline, busy, error
    last_task_at TIMESTAMP WITH TIME ZONE,
    error_message TEXT,
    
    -- Timestamps
    created_at TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc', now()),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc', now()),
    last_heartbeat TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc', now())
);

-- Indexes
CREATE INDEX idx_worker_health_worker_id ON public.worker_health(worker_id);
CREATE INDEX idx_worker_health_status ON public.worker_health(status);
CREATE INDEX idx_worker_health_last_heartbeat ON public.worker_health(last_heartbeat DESC);

-- Enable RLS (admins only can read this)
ALTER TABLE public.worker_health ENABLE ROW LEVEL SECURITY;

-- RLS Policy - allow authenticated users to read (for dashboard)
CREATE POLICY "Authenticated users can view worker health" ON public.worker_health
    FOR SELECT USING (auth.role() = 'authenticated');

-- Allow system to insert/update
CREATE POLICY "System can manage worker health" ON public.worker_health
    FOR ALL USING (true);


-- ============================================
-- Redis Queue Metrics Table (snapshot)
-- ============================================
CREATE TABLE IF NOT EXISTS public.queue_metrics (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    
    -- Queue information
    queue_name TEXT NOT NULL,
    
    -- Metrics
    pending_count INTEGER DEFAULT 0,
    active_count INTEGER DEFAULT 0,
    failed_count INTEGER DEFAULT 0,
    completed_count INTEGER DEFAULT 0,
    
    -- Rate metrics
    processing_rate DECIMAL(10, 2), -- tasks per minute
    average_task_duration DECIMAL(10, 2), -- seconds
    
    -- Timestamp (snapshot time)
    measured_at TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc', now())
);

-- Index for time-series queries
CREATE INDEX idx_queue_metrics_measured_at ON public.queue_metrics(measured_at DESC);
CREATE INDEX idx_queue_metrics_queue_name ON public.queue_metrics(queue_name);

-- Enable RLS
ALTER TABLE public.queue_metrics ENABLE ROW LEVEL SECURITY;

-- RLS Policy
CREATE POLICY "Authenticated users can view queue metrics" ON public.queue_metrics
    FOR SELECT USING (auth.role() = 'authenticated');


-- ============================================
-- Function: Auto-update updated_at timestamp
-- ============================================
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = timezone('utc', now());
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Apply trigger to DLQ
DROP TRIGGER IF EXISTS update_dlq_updated_at ON public.dead_letter_queue;
CREATE TRIGGER update_dlq_updated_at
    BEFORE UPDATE ON public.dead_letter_queue
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Apply trigger to worker_health
DROP TRIGGER IF EXISTS update_worker_health_updated_at ON public.worker_health;
CREATE TRIGGER update_worker_health_updated_at
    BEFORE UPDATE ON public.worker_health
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();


-- ============================================
-- Function: Mark workers offline if no heartbeat
-- ============================================
CREATE OR REPLACE FUNCTION mark_stale_workers_offline()
RETURNS void AS $$
BEGIN
    UPDATE public.worker_health
    SET status = 'offline'
    WHERE status = 'online'
    AND last_heartbeat < (timezone('utc', now()) - interval '2 minutes');
END;
$$ LANGUAGE plpgsql;

-- You can call this periodically or via a cron job
-- SELECT cron.schedule('mark-stale-workers', '* * * * *', 'SELECT mark_stale_workers_offline()');
