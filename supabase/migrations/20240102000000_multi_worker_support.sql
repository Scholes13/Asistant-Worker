-- Moviestream Database Schema
-- Migration: Multi-Worker Support & Destination Options

-- ============================================
-- Telegram Workers Table (Multi-account support)
-- ============================================
CREATE TABLE IF NOT EXISTS public.telegram_workers (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    
    -- Worker info
    name VARCHAR(100) NOT NULL,
    description TEXT,
    
    -- Account type: 'userbot' (Pyrogram session) or 'bot' (Bot API token)
    account_type VARCHAR(20) NOT NULL DEFAULT 'userbot',
    
    -- Credentials (encrypted in practice)
    -- For Userbot (Pyrogram)
    session_string TEXT,
    phone_number VARCHAR(20),
    
    -- For Bot API
    bot_token TEXT,
    
    -- Telegram account info (populated after connection)
    telegram_id BIGINT,
    username VARCHAR(100),
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    
    -- Status
    is_active BOOLEAN DEFAULT true,
    is_connected BOOLEAN DEFAULT false,
    connection_error TEXT,
    last_connected_at TIMESTAMPTZ,
    last_used_at TIMESTAMPTZ,
    
    -- Statistics
    total_uploads INTEGER DEFAULT 0,
    total_downloads INTEGER DEFAULT 0,
    total_errors INTEGER DEFAULT 0,
    
    -- Rate limiting info
    last_flood_wait_at TIMESTAMPTZ,
    flood_wait_until TIMESTAMPTZ,
    
    -- Worker capabilities
    can_download BOOLEAN DEFAULT true,
    can_upload BOOLEAN DEFAULT true,
    
    -- Priority (lower = higher priority for load balancing)
    priority INTEGER DEFAULT 10,
    
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Enable RLS
ALTER TABLE public.telegram_workers ENABLE ROW LEVEL SECURITY;

-- RLS Policies
CREATE POLICY "Users can view own workers" ON public.telegram_workers
    FOR SELECT USING (auth.uid() = user_id);

CREATE POLICY "Users can insert own workers" ON public.telegram_workers
    FOR INSERT WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Users can update own workers" ON public.telegram_workers
    FOR UPDATE USING (auth.uid() = user_id);

CREATE POLICY "Users can delete own workers" ON public.telegram_workers
    FOR DELETE USING (auth.uid() = user_id);

-- Indexes
CREATE INDEX idx_telegram_workers_user_id ON public.telegram_workers(user_id);
CREATE INDEX idx_telegram_workers_is_active ON public.telegram_workers(is_active);
CREATE INDEX idx_telegram_workers_is_connected ON public.telegram_workers(is_connected);


-- ============================================
-- Update mirror_jobs: Add worker assignment & destination options
-- ============================================

-- Add download worker reference
ALTER TABLE public.mirror_jobs 
ADD COLUMN IF NOT EXISTS download_worker_id UUID REFERENCES public.telegram_workers(id) ON DELETE SET NULL;

-- Add upload worker reference
ALTER TABLE public.mirror_jobs 
ADD COLUMN IF NOT EXISTS upload_worker_id UUID REFERENCES public.telegram_workers(id) ON DELETE SET NULL;

-- Add destination type
-- Values: 'telegram', 'local_storage', 'both', 'download_only'
ALTER TABLE public.mirror_jobs 
ADD COLUMN IF NOT EXISTS destination_type VARCHAR(30) DEFAULT 'telegram';

-- Add local storage path (for local_storage or both destination)
ALTER TABLE public.mirror_jobs 
ADD COLUMN IF NOT EXISTS local_storage_path TEXT;

-- Add storage settings as JSON
ALTER TABLE public.mirror_jobs 
ADD COLUMN IF NOT EXISTS storage_settings JSONB DEFAULT '{}';
-- Structure: {
--   "keep_original_filename": true,
--   "organize_by_date": false,
--   "create_subfolder": true,
--   "subfolder_name": "channel_name"
-- }

-- Index for worker queries
CREATE INDEX IF NOT EXISTS idx_mirror_jobs_download_worker ON public.mirror_jobs(download_worker_id);
CREATE INDEX IF NOT EXISTS idx_mirror_jobs_upload_worker ON public.mirror_jobs(upload_worker_id);


-- ============================================
-- Update sync_rules: Add worker assignment & destination options
-- ============================================

-- Add download worker reference
ALTER TABLE public.sync_rules 
ADD COLUMN IF NOT EXISTS download_worker_id UUID REFERENCES public.telegram_workers(id) ON DELETE SET NULL;

-- Add upload worker reference
ALTER TABLE public.sync_rules 
ADD COLUMN IF NOT EXISTS upload_worker_id UUID REFERENCES public.telegram_workers(id) ON DELETE SET NULL;

-- Add destination type
ALTER TABLE public.sync_rules 
ADD COLUMN IF NOT EXISTS destination_type VARCHAR(30) DEFAULT 'telegram';

-- Add local storage path
ALTER TABLE public.sync_rules 
ADD COLUMN IF NOT EXISTS local_storage_path TEXT;

-- Add storage settings
ALTER TABLE public.sync_rules 
ADD COLUMN IF NOT EXISTS storage_settings JSONB DEFAULT '{}';

-- Index for worker queries
CREATE INDEX IF NOT EXISTS idx_sync_rules_download_worker ON public.sync_rules(download_worker_id);
CREATE INDEX IF NOT EXISTS idx_sync_rules_upload_worker ON public.sync_rules(upload_worker_id);


-- ============================================
-- Download Logs Table: Add worker reference
-- ============================================
ALTER TABLE public.download_logs 
ADD COLUMN IF NOT EXISTS worker_id UUID REFERENCES public.telegram_workers(id) ON DELETE SET NULL;

ALTER TABLE public.download_logs 
ADD COLUMN IF NOT EXISTS destination_type VARCHAR(30) DEFAULT 'telegram';

ALTER TABLE public.download_logs 
ADD COLUMN IF NOT EXISTS local_file_path TEXT;


-- ============================================
-- Worker Activity Logs (for monitoring)
-- ============================================
CREATE TABLE IF NOT EXISTS public.worker_activity_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    worker_id UUID NOT NULL REFERENCES public.telegram_workers(id) ON DELETE CASCADE,
    
    -- Activity info
    activity_type VARCHAR(50) NOT NULL, -- 'download', 'upload', 'connect', 'disconnect', 'error', 'flood_wait'
    job_id UUID REFERENCES public.mirror_jobs(id) ON DELETE SET NULL,
    
    -- Details
    message TEXT,
    details JSONB DEFAULT '{}',
    
    -- For file activities
    file_name TEXT,
    file_size BIGINT,
    
    -- Status
    status VARCHAR(20), -- 'success', 'failed', 'pending'
    error_message TEXT,
    
    -- Duration (for downloads/uploads)
    duration_seconds INTEGER,
    
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Enable RLS
ALTER TABLE public.worker_activity_logs ENABLE ROW LEVEL SECURITY;

-- RLS Policies (via worker ownership)
CREATE POLICY "Users can view own worker logs" ON public.worker_activity_logs
    FOR SELECT USING (
        EXISTS (
            SELECT 1 FROM public.telegram_workers 
            WHERE id = worker_activity_logs.worker_id 
            AND user_id = auth.uid()
        )
    );

-- Indexes
CREATE INDEX idx_worker_activity_worker_id ON public.worker_activity_logs(worker_id);
CREATE INDEX idx_worker_activity_type ON public.worker_activity_logs(activity_type);
CREATE INDEX idx_worker_activity_created_at ON public.worker_activity_logs(created_at DESC);

-- Auto-cleanup old logs (keep last 7 days)
-- This can be run via a cron job or Supabase scheduled function


-- ============================================
-- User Settings: Add default worker preferences
-- ============================================
ALTER TABLE public.user_settings 
ADD COLUMN IF NOT EXISTS default_download_worker_id UUID REFERENCES public.telegram_workers(id) ON DELETE SET NULL;

ALTER TABLE public.user_settings 
ADD COLUMN IF NOT EXISTS default_upload_worker_id UUID REFERENCES public.telegram_workers(id) ON DELETE SET NULL;

ALTER TABLE public.user_settings 
ADD COLUMN IF NOT EXISTS default_destination_type VARCHAR(30) DEFAULT 'telegram';

ALTER TABLE public.user_settings 
ADD COLUMN IF NOT EXISTS default_local_storage_path TEXT DEFAULT '/data/moviestream';


-- ============================================
-- Helper function: Get available worker for user
-- ============================================
CREATE OR REPLACE FUNCTION public.get_available_worker(
    p_user_id UUID,
    p_capability VARCHAR DEFAULT 'both' -- 'download', 'upload', 'both'
)
RETURNS UUID AS $$
DECLARE
    v_worker_id UUID;
BEGIN
    SELECT id INTO v_worker_id
    FROM public.telegram_workers
    WHERE user_id = p_user_id
      AND is_active = true
      AND is_connected = true
      AND (flood_wait_until IS NULL OR flood_wait_until < NOW())
      AND (
          (p_capability = 'download' AND can_download = true) OR
          (p_capability = 'upload' AND can_upload = true) OR
          (p_capability = 'both' AND can_download = true AND can_upload = true)
      )
    ORDER BY 
        priority ASC,
        last_used_at ASC NULLS FIRST
    LIMIT 1;
    
    RETURN v_worker_id;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;


-- ============================================
-- Trigger: Update worker stats after activity
-- ============================================
CREATE OR REPLACE FUNCTION public.update_worker_stats()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.activity_type = 'upload' AND NEW.status = 'success' THEN
        UPDATE public.telegram_workers
        SET total_uploads = total_uploads + 1,
            last_used_at = NOW(),
            updated_at = NOW()
        WHERE id = NEW.worker_id;
    ELSIF NEW.activity_type = 'download' AND NEW.status = 'success' THEN
        UPDATE public.telegram_workers
        SET total_downloads = total_downloads + 1,
            last_used_at = NOW(),
            updated_at = NOW()
        WHERE id = NEW.worker_id;
    ELSIF NEW.status = 'failed' THEN
        UPDATE public.telegram_workers
        SET total_errors = total_errors + 1,
            updated_at = NOW()
        WHERE id = NEW.worker_id;
    END IF;
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

DROP TRIGGER IF EXISTS on_worker_activity ON public.worker_activity_logs;
CREATE TRIGGER on_worker_activity
    AFTER INSERT ON public.worker_activity_logs
    FOR EACH ROW EXECUTE FUNCTION public.update_worker_stats();
