-- Moviestream Database Schema
-- Migration: Initial Setup

-- Enable required extensions (with schema specification for Supabase)
CREATE EXTENSION IF NOT EXISTS "uuid-ossp" WITH SCHEMA extensions;

-- ============================================
-- Profiles Table (extends auth.users)
-- ============================================
CREATE TABLE IF NOT EXISTS public.profiles (
    id UUID PRIMARY KEY REFERENCES auth.users(id) ON DELETE CASCADE,
    email TEXT,
    full_name TEXT,
    avatar_url TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc', now()),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc', now())
);

-- Enable RLS
ALTER TABLE public.profiles ENABLE ROW LEVEL SECURITY;

-- RLS Policies
CREATE POLICY "Users can view own profile" ON public.profiles
    FOR SELECT USING (auth.uid() = id);

CREATE POLICY "Users can update own profile" ON public.profiles
    FOR UPDATE USING (auth.uid() = id);

-- Auto-create profile on user signup
CREATE OR REPLACE FUNCTION public.handle_new_user()
RETURNS TRIGGER AS $$
BEGIN
    INSERT INTO public.profiles (id, email, full_name, avatar_url)
    VALUES (
        NEW.id,
        NEW.email,
        NEW.raw_user_meta_data->>'full_name',
        NEW.raw_user_meta_data->>'avatar_url'
    );
    RETURN NEW;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

DROP TRIGGER IF EXISTS on_auth_user_created ON auth.users;
CREATE TRIGGER on_auth_user_created
    AFTER INSERT ON auth.users
    FOR EACH ROW EXECUTE FUNCTION public.handle_new_user();


-- ============================================
-- Mirror Jobs Table
-- ============================================
CREATE TABLE IF NOT EXISTS public.mirror_jobs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    
    -- Source channel
    source_channel_id BIGINT NOT NULL,
    source_channel_name TEXT,
    
    -- Target channel
    target_channel_id BIGINT NOT NULL,
    target_channel_name TEXT,
    
    -- Job configuration
    job_type TEXT NOT NULL DEFAULT 'full', -- full, last_n, date_range
    last_n INTEGER,
    from_date DATE,
    to_date DATE,
    options JSONB DEFAULT '{}',
    
    -- Status
    status TEXT NOT NULL DEFAULT 'queued', -- queued, running, paused, completed, failed, cancelled
    
    -- Progress
    total_messages INTEGER DEFAULT 0,
    processed_count INTEGER DEFAULT 0,
    success_count INTEGER DEFAULT 0,
    failed_count INTEGER DEFAULT 0,
    skipped_count INTEGER DEFAULT 0,
    
    -- Current state
    current_video TEXT,
    error_message TEXT,
    
    -- Resume support
    last_processed_message_id BIGINT,
    
    -- Timestamps
    created_at TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc', now()),
    started_at TIMESTAMP WITH TIME ZONE,
    completed_at TIMESTAMP WITH TIME ZONE
);

-- Enable RLS
ALTER TABLE public.mirror_jobs ENABLE ROW LEVEL SECURITY;

-- RLS Policies
CREATE POLICY "Users can view own jobs" ON public.mirror_jobs
    FOR SELECT USING (auth.uid() = user_id);

CREATE POLICY "Users can insert own jobs" ON public.mirror_jobs
    FOR INSERT WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Users can update own jobs" ON public.mirror_jobs
    FOR UPDATE USING (auth.uid() = user_id);

-- Indexes
CREATE INDEX idx_mirror_jobs_user_id ON public.mirror_jobs(user_id);
CREATE INDEX idx_mirror_jobs_status ON public.mirror_jobs(status);
CREATE INDEX idx_mirror_jobs_created_at ON public.mirror_jobs(created_at DESC);


-- ============================================
-- Mirror History Table (individual video records)
-- ============================================
CREATE TABLE IF NOT EXISTS public.mirror_history (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    job_id UUID NOT NULL REFERENCES public.mirror_jobs(id) ON DELETE CASCADE,
    
    source_message_id BIGINT NOT NULL,
    target_message_id BIGINT,
    
    -- Video info
    title TEXT,
    file_size BIGINT,
    duration INTEGER,
    
    -- Status
    status TEXT NOT NULL DEFAULT 'pending', -- pending, success, failed, skipped
    error_message TEXT,
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc', now())
);

-- Enable RLS
ALTER TABLE public.mirror_history ENABLE ROW LEVEL SECURITY;

-- RLS Policies (via job ownership)
CREATE POLICY "Users can view own history" ON public.mirror_history
    FOR SELECT USING (
        EXISTS (
            SELECT 1 FROM public.mirror_jobs 
            WHERE id = mirror_history.job_id 
            AND user_id = auth.uid()
        )
    );

-- Indexes
CREATE INDEX idx_mirror_history_job_id ON public.mirror_history(job_id);
CREATE INDEX idx_mirror_history_source_message ON public.mirror_history(job_id, source_message_id);


-- ============================================
-- Sync Rules Table (auto-sync configuration)
-- ============================================
CREATE TABLE IF NOT EXISTS public.sync_rules (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    
    -- Source channel
    source_channel_id BIGINT NOT NULL,
    source_channel_name TEXT,
    
    -- Target channel
    target_channel_id BIGINT NOT NULL,
    target_channel_name TEXT,
    
    -- Status
    is_active BOOLEAN NOT NULL DEFAULT true,
    is_paused BOOLEAN NOT NULL DEFAULT false,
    
    -- Filters
    filters JSONB DEFAULT '{}',
    -- Structure: {
    --   "video_only": true,
    --   "min_duration": 60,
    --   "max_duration": 3600,
    --   "min_file_size": null,
    --   "max_file_size": null,
    --   "keywords": [],
    --   "exclude_keywords": []
    -- }
    
    -- Caption settings
    caption_settings JSONB DEFAULT '{}',
    -- Structure: {
    --   "keep_original": true,
    --   "prefix": "",
    --   "suffix": ""
    -- }
    
    -- Stats
    total_synced INTEGER DEFAULT 0,
    last_synced_at TIMESTAMP WITH TIME ZONE,
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc', now()),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc', now())
);

-- Enable RLS
ALTER TABLE public.sync_rules ENABLE ROW LEVEL SECURITY;

-- RLS Policies
CREATE POLICY "Users can view own rules" ON public.sync_rules
    FOR SELECT USING (auth.uid() = user_id);

CREATE POLICY "Users can insert own rules" ON public.sync_rules
    FOR INSERT WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Users can update own rules" ON public.sync_rules
    FOR UPDATE USING (auth.uid() = user_id);

CREATE POLICY "Users can delete own rules" ON public.sync_rules
    FOR DELETE USING (auth.uid() = user_id);

-- Indexes
CREATE INDEX idx_sync_rules_user_id ON public.sync_rules(user_id);
CREATE INDEX idx_sync_rules_source ON public.sync_rules(source_channel_id);
CREATE INDEX idx_sync_rules_active ON public.sync_rules(is_active) WHERE is_active = true;


-- ============================================
-- Sync History Table
-- ============================================
CREATE TABLE IF NOT EXISTS public.sync_history (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    rule_id UUID NOT NULL REFERENCES public.sync_rules(id) ON DELETE CASCADE,
    
    source_message_id BIGINT NOT NULL,
    target_message_id BIGINT,
    
    status TEXT NOT NULL DEFAULT 'success',
    error_message TEXT,
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc', now())
);

-- Enable RLS
ALTER TABLE public.sync_history ENABLE ROW LEVEL SECURITY;

-- RLS Policy
CREATE POLICY "Users can view own sync history" ON public.sync_history
    FOR SELECT USING (
        EXISTS (
            SELECT 1 FROM public.sync_rules 
            WHERE id = sync_history.rule_id 
            AND user_id = auth.uid()
        )
    );

-- Index
CREATE INDEX idx_sync_history_rule_id ON public.sync_history(rule_id);


-- ============================================
-- Download Logs Table (external URL downloads)
-- ============================================
CREATE TABLE IF NOT EXISTS public.download_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    
    -- Source
    url TEXT NOT NULL,
    platform TEXT, -- youtube, tiktok, instagram, twitter, facebook, other
    
    -- Download settings
    quality TEXT DEFAULT '720',
    
    -- Target (optional)
    target_channel_id BIGINT,
    target_message_id BIGINT,
    
    -- Video info (populated after download)
    title TEXT,
    description TEXT,
    duration INTEGER,
    file_size BIGINT,
    thumbnail_url TEXT,
    
    -- Status
    status TEXT NOT NULL DEFAULT 'queued', -- queued, downloading, uploading, completed, failed
    progress INTEGER DEFAULT 0,
    error_message TEXT,
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc', now()),
    completed_at TIMESTAMP WITH TIME ZONE
);

-- Enable RLS
ALTER TABLE public.download_logs ENABLE ROW LEVEL SECURITY;

-- RLS Policies
CREATE POLICY "Users can view own downloads" ON public.download_logs
    FOR SELECT USING (auth.uid() = user_id);

CREATE POLICY "Users can insert own downloads" ON public.download_logs
    FOR INSERT WITH CHECK (auth.uid() = user_id);

-- Indexes
CREATE INDEX idx_download_logs_user_id ON public.download_logs(user_id);
CREATE INDEX idx_download_logs_status ON public.download_logs(status);
CREATE INDEX idx_download_logs_created_at ON public.download_logs(created_at DESC);


-- ============================================
-- User Settings Table
-- ============================================
CREATE TABLE IF NOT EXISTS public.user_settings (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL UNIQUE REFERENCES auth.users(id) ON DELETE CASCADE,
    
    -- Default channels
    default_target_channel BIGINT,
    
    -- Preferences
    default_quality TEXT DEFAULT '720',
    enable_notifications BOOLEAN DEFAULT true,
    
    -- Telegram connection
    telegram_user_id BIGINT,
    telegram_username TEXT,
    is_telegram_connected BOOLEAN DEFAULT false,
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc', now()),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc', now())
);

-- Enable RLS
ALTER TABLE public.user_settings ENABLE ROW LEVEL SECURITY;

-- RLS Policies
CREATE POLICY "Users can view own settings" ON public.user_settings
    FOR SELECT USING (auth.uid() = user_id);

CREATE POLICY "Users can insert own settings" ON public.user_settings
    FOR INSERT WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Users can update own settings" ON public.user_settings
    FOR UPDATE USING (auth.uid() = user_id);

-- Index
CREATE UNIQUE INDEX idx_user_settings_user_id ON public.user_settings(user_id);


-- ============================================
-- Enable Realtime for relevant tables
-- ============================================
ALTER PUBLICATION supabase_realtime ADD TABLE public.mirror_jobs;
ALTER PUBLICATION supabase_realtime ADD TABLE public.sync_rules;
ALTER PUBLICATION supabase_realtime ADD TABLE public.download_logs;
