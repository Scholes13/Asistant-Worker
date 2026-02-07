-- Allow NULL for source_channel_id (will be resolved by worker from channel name)
ALTER TABLE mirror_jobs
ALTER COLUMN source_channel_id DROP NOT NULL;
