-- Add local_path column to mirror_history
ALTER TABLE mirror_history
ADD COLUMN IF NOT EXISTS local_path TEXT;

-- Add comment
COMMENT ON COLUMN mirror_history.local_path IS 'Path to locally saved file when destination_type includes local';
