"""
Quick migration runner - Add api_id and api_hash columns to telegram_workers
"""
import os
from supabase import create_client

# Load from environment or hardcode for testing
SUPABASE_URL = os.getenv("SUPABASE_URL", "http://localhost:54321")
SUPABASE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY", "")

if not SUPABASE_KEY:
    print("❌ SUPABASE_SERVICE_ROLE_KEY not set!")
    print("Set it in your environment or update this script")
    exit(1)

print("🔄 Running migration: Add API credentials to telegram_workers...")

try:
    supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
    
    # Run raw SQL via Supabase RPC (if available) or use PostgREST
    # Since Supabase Python SDK doesn't have direct SQL execution,
    # we'll need to use the SQL Editor in Supabase Dashboard
    
    print("\n📋 Please run this SQL in your Supabase SQL Editor:")
    print("=" * 60)
    print("""
ALTER TABLE public.telegram_workers 
ADD COLUMN IF NOT EXISTS api_id INTEGER,
ADD COLUMN IF NOT EXISTS api_hash TEXT;

-- Add comments for documentation
COMMENT ON COLUMN public.telegram_workers.api_id IS 'Telegram API ID from my.telegram.org';
COMMENT ON COLUMN public.telegram_workers.api_hash IS 'Telegram API Hash from my.telegram.org';
    """)
    print("=" * 60)
    
    print("\n✅ Copy the SQL above and run it in Supabase Dashboard > SQL Editor")
    print("   Or use Supabase CLI: supabase db push")
    
except Exception as e:
    print(f"❌ Error: {e}")
