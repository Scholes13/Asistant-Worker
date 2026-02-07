-- Migration: Add network metrics to queue_metrics table
-- Date: 2026-02-02

-- Add new columns for network and task tracking to queue_metrics
ALTER TABLE public.queue_metrics
ADD COLUMN IF NOT EXISTS download_speed_mbps FLOAT,
ADD COLUMN IF NOT EXISTS upload_speed_mbps FLOAT,
ADD COLUMN IF NOT EXISTS avg_download_speed_mbps FLOAT,
ADD COLUMN IF NOT EXISTS avg_upload_speed_mbps FLOAT,
ADD COLUMN IF NOT EXISTS total_bytes_downloaded BIGINT DEFAULT 0,
ADD COLUMN IF NOT EXISTS total_bytes_uploaded BIGINT DEFAULT 0,
ADD COLUMN IF NOT EXISTS current_file TEXT,
ADD COLUMN IF NOT EXISTS current_file_size_mb FLOAT,
ADD COLUMN IF NOT EXISTS current_progress_percent FLOAT,
ADD COLUMN IF NOT EXISTS estimated_time_remaining_seconds INTEGER;

-- Add comments for documentation
COMMENT ON COLUMN public.queue_metrics.download_speed_mbps IS 'Current download speed in Mbps';
COMMENT ON COLUMN public.queue_metrics.upload_speed_mbps IS 'Current upload speed in Mbps';
COMMENT ON COLUMN public.queue_metrics.avg_download_speed_mbps IS 'Average download speed in Mbps';
COMMENT ON COLUMN public.queue_metrics.avg_upload_speed_mbps IS 'Average upload speed in Mbps';
COMMENT ON COLUMN public.queue_metrics.total_bytes_downloaded IS 'Total bytes downloaded in current session';
COMMENT ON COLUMN public.queue_metrics.total_bytes_uploaded IS 'Total bytes uploaded in current session';
COMMENT ON COLUMN public.queue_metrics.current_file IS 'Name of file currently being processed';
COMMENT ON COLUMN public.queue_metrics.current_file_size_mb IS 'Size of current file in MB';
COMMENT ON COLUMN public.queue_metrics.current_progress_percent IS 'Progress percentage of current task';
COMMENT ON COLUMN public.queue_metrics.estimated_time_remaining_seconds IS 'ETA for current task in seconds';
