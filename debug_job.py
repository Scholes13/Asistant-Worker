"""
Quick script to check job status in database
Run this to see what's happening with your stuck job
"""
import os
from supabase import create_client

# Load from environment or hardcode
SUPABASE_URL = os.getenv('SUPABASE_URL', 'YOUR_SUPABASE_URL')
SUPABASE_KEY = os.getenv('SUPABASE_SERVICE_ROLE_KEY', 'YOUR_SUPABASE_KEY')

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

print("\n" + "="*60)
print("CHECKING ALL MIRROR JOBS")
print("="*60 + "\n")

# Get all jobs
result = supabase.table('mirror_jobs')\
    .select('*')\
    .order('created_at', desc=True)\
    .limit(10)\
    .execute()

for job in result.data:
    print(f"Job ID: {job['id']}")
    print(f"  Status: {job['status']}")
    print(f"  Source: {job.get('source_channel_name', 'N/A')}")
    print(f"  Target: {job.get('target_channel_name', 'N/A')}")
    print(f"  Processed: {job.get('processed_count', 0)}")
    print(f"  Success: {job.get('success_count', 0)}")
    print(f"  Failed: {job.get('failed_count', 0)}")
    print(f"  Created: {job['created_at']}")
    print(f"  Started: {job.get('started_at', 'Not started')}")
    print("-" * 60)

print("\n" + "="*60)
print("CHECKING MIRROR HISTORY (Last 10 records)")
print("="*60 + "\n")

history = supabase.table('mirror_history')\
    .select('*')\
    .order('created_at', desc=True)\
    .limit(10)\
    .execute()

if history.data:
    for record in history.data:
        print(f"Job: {record['job_id'][:8]}... | Message ID: {record['source_message_id']} | Status: {record['status']}")
else:
    print("⚠️  No history records found (This explains why resume is not working!)")

print("\n" + "="*60)
print("RECOMMENDATION")
print("="*60)
print("""
If you see:
- Status = 'running' but no recent activity → Job is stuck
- History is empty → Resume logic will reset to fresh start

ACTION:
1. Cancel stuck job from dashboard
2. Restart worker: py -m src.main
3. Start new job
4. Watch for logs: "📨 Message #1", "🎥 Found video #1"
""")
