'use client'

import { useEffect, useState } from 'react'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import { createClient } from '@/lib/supabase/client'
import { cn } from '@/lib/utils'
import { Activity, Download, Upload, Clock, Zap, Loader2 } from 'lucide-react'

interface WorkerActivity {
  worker_id: string
  worker_name: string
  status: 'idle' | 'downloading' | 'uploading' | 'waiting' | 'processing'
  current_job_id?: string
  current_video?: string
  progress?: {
    current: number
    total: number
  }
  waiting_seconds?: number
  message?: string
}

export function WorkerActivityPanel() {
  const supabase = createClient()
  const queryClient = useQueryClient()
  const [activities, setActivities] = useState<WorkerActivity[]>([])

  // Fetch workers from database
  const { data: workers } = useQuery({
    queryKey: ['workers'],
    queryFn: async () => {
      const { data: { user } } = await supabase.auth.getUser()
      if (!user) return []
      
      const { data } = await supabase
        .from('telegram_workers')
        .select('*')
        .eq('user_id', user.id)
      
      return data || []
    },
  })

  // Fetch current running jobs for activity info
  const { data: runningJobs } = useQuery({
    queryKey: ['running-jobs'],
    queryFn: async () => {
      const { data: { user } } = await supabase.auth.getUser()
      if (!user) return []
      
      const { data } = await supabase
        .from('mirror_jobs')
        .select('*')
        .eq('user_id', user.id)
        .in('status', ['running', 'paused'])
      
      return data || []
    },
    refetchInterval: 2000, // Refetch every 2 seconds
  })

  // Build activity list from workers and jobs
  useEffect(() => {
    if (!workers) return

    const activityList: WorkerActivity[] = workers.map(worker => {
      const job = runningJobs?.find(j => 
        j.download_worker_id === worker.id || j.upload_worker_id === worker.id
      )

      if (job) {
        const progress = job.processed_count || 0
        const total = job.total_messages || 0
        
        return {
          worker_id: worker.id,
          worker_name: worker.name || worker.first_name || 'Worker',
          status: job.status === 'paused' ? 'waiting' : 'downloading',
          current_job_id: job.id,
          current_video: job.source_channel_name,
          progress: { current: progress, total },
          message: job.status === 'paused' 
            ? 'Paused' 
            : `Mirroring ${job.source_channel_name}`,
        }
      }

      return {
        worker_id: worker.id,
        worker_name: worker.name || worker.first_name || 'Worker',
        status: worker.is_connected ? 'idle' : 'waiting',
        message: worker.is_connected ? 'Waiting for jobs...' : 'Disconnected',
      }
    })

    setActivities(activityList)
  }, [workers, runningJobs])

  // Realtime subscription
  useEffect(() => {
    const channel = supabase
      .channel('worker-activity')
      .on(
        'postgres_changes',
        { event: '*', schema: 'public', table: 'mirror_jobs' },
        () => {
          queryClient.invalidateQueries({ queryKey: ['running-jobs'] })
        }
      )
      .subscribe()

    return () => {
      supabase.removeChannel(channel)
    }
  }, [supabase, queryClient])

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'downloading':
        return <Download className="h-4 w-4 animate-pulse" />
      case 'uploading':
        return <Upload className="h-4 w-4 animate-pulse" />
      case 'processing':
        return <Loader2 className="h-4 w-4 animate-spin" />
      case 'waiting':
        return <Clock className="h-4 w-4" />
      default:
        return <Zap className="h-4 w-4" />
    }
  }

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'downloading':
      case 'uploading':
      case 'processing':
        return 'text-primary bg-primary/10'
      case 'waiting':
        return 'text-orange-500 bg-orange-500/10'
      default:
        return 'text-muted-foreground bg-secondary'
    }
  }

  if (!activities.length) {
    return null
  }

  return (
    <div className="rounded-xl bg-card border border-border p-6 shadow-sm">
      <div className="flex items-center gap-2 mb-4">
        <Activity className="h-5 w-5 text-primary" />
        <h3 className="text-lg font-semibold text-foreground">Worker Activity</h3>
      </div>

      <div className="space-y-3">
        {activities.map((activity) => (
          <div
            key={activity.worker_id}
            className="flex items-center gap-3 p-3 rounded-lg bg-secondary/20 border border-border"
          >
            <div className={cn("p-2 rounded-lg", getStatusColor(activity.status))}>
              {getStatusIcon(activity.status)}
            </div>

            <div className="flex-1 min-w-0">
              <div className="flex items-center gap-2">
                <span className="font-medium text-sm text-foreground">
                  {activity.worker_name}
                </span>
                <span className={cn(
                  "text-xs px-2 py-0.5 rounded-full capitalize",
                  getStatusColor(activity.status)
                )}>
                  {activity.status}
                </span>
              </div>
              
              <p className="text-xs text-muted-foreground mt-1 truncate">
                {activity.message}
              </p>

              {activity.progress && activity.progress.total > 0 && (
                <div className="flex items-center gap-2 mt-2">
                  <div className="flex-1 h-1 bg-secondary rounded-full overflow-hidden">
                    <div
                      className="h-full bg-primary rounded-full transition-all"
                      style={{ 
                        width: `${(activity.progress.current / activity.progress.total) * 100}%` 
                      }}
                    />
                  </div>
                  <span className="text-xs text-muted-foreground">
                    {activity.progress.current}/{activity.progress.total}
                  </span>
                </div>
              )}

              {activity.waiting_seconds && (
                <p className="text-xs text-orange-500 mt-1">
                  ⏳ Waiting {activity.waiting_seconds}s (anti-ban)
                </p>
              )}
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
