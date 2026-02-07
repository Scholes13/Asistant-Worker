-- Migration: Add API Credentials to Telegram Workers
-- Add api_id and api_hash columns for Telegram API authentication

ALTER TABLE public.telegram_workers 
ADD COLUMN IF NOT EXISTS api_id INTEGER,
ADD COLUMN IF NOT EXISTS api_hash TEXT;

-- Add comment for documentation
COMMENT ON COLUMN public.telegram_workers.api_id IS 'Telegram API ID from my.telegram.org';
COMMENT ON COLUMN public.telegram_workers.api_hash IS 'Telegram API Hash from my.telegram.org';
