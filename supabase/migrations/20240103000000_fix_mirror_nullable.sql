-- Fix: Allow NULL for target_channel_id when destination is local/download_only
-- Run this in Supabase SQL Editor

-- Allow target_channel_id to be NULL (for local storage only jobs)
ALTER TABLE public.mirror_jobs 
ALTER COLUMN target_channel_id DROP NOT NULL;

-- Also allow target_channel_name to be NULL
ALTER TABLE public.mirror_jobs 
ALTER COLUMN target_channel_name DROP NOT NULL;
