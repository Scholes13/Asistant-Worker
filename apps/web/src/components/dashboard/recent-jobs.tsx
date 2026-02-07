'use client'

import { useEffect } from 'react'
import { useQuery, useQueryClient, useMutation } from '@tanstack/react-query'
import { mirrorApi } from '@/lib/api'
import { createClient } from '@/lib/supabase/client'
import { cn } from '@/lib/utils'
import { Clock, Play, Pause, CheckCircle2, XCircle, AlertCircle, ListTodo, MoreHorizontal, Square, FolderDown } from 'lucide-react'
import { Button } from '@/components/ui/button'
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from '@/components/ui/dropdown-menu'
import { useToast } from '@/hooks/use-toast'
import Link from 'next/link'

const statusConfig: Record<string, { color: string; bgColor: string; icon: any; label: string }> = {
  queued: { color: 'text-yellow-500', bgColor: 'bg-yellow-500/10', icon: Clock, label: 'Queued' },
  running: { color: 'text-primary', bgColor: 'bg-primary/10', icon: Play, label: 'Running' },
  paused: { color: 'text-orange-500', bgColor: 'bg-orange-500/10', icon: Pause, label: 'Paused' },
  completed: { color: 'text-primary', bgColor: 'bg-primary/10', icon: CheckCircle2, label: 'Completed' },
  failed: { color: 'text-destructive', bgColor: 'bg-destructive/10', icon: XCircle, label: 'Failed' },
  cancelled: { color: 'text-muted-foreground', bgColor: 'bg-secondary', icon: AlertCircle, label: 'Cancelled' },
}

export function RecentJobs() {
  const queryClient = useQueryClient()
  const { toast } = useToast()
  const supabase = createClient()

  const { data, isLoading } = useQuery({
    queryKey: ['recent-jobs'],
    queryFn: async () => {
      const response = await mirrorApi.list({ limit: 5 })
      return response.data
    },
    staleTime: 10000, // 10 seconds - rely on realtime for updates
    // Removed refetchInterval - using Supabase Realtime instead (more efficient)
  })

  // Realtime subscription for job updates (replaces polling)
  useEffect(() => {
    const channel = supabase
      .channel('mirror-jobs-realtime')
      .on(
        'postgres_changes',
        { event: '*', schema: 'public', table: 'mirror_jobs' },
        (payload) => {
          // Only refetch, don't log to avoid console spam
          queryClient.invalidateQueries({ queryKey: ['recent-jobs'] })
          queryClient.invalidateQueries({ queryKey: ['dashboard-stats'] })
        }
      )
      .subscribe()

    return () => {
      supabase.removeChannel(channel)
    }
  }, [supabase, queryClient])

  // Mutations
  const pauseMutation = useMutation({
    mutationFn: (jobId: string) => mirrorApi.pause(jobId),
    onSuccess: () => {
      toast({ title: 'Job paused', description: 'Mirror job has been paused' })
      queryClient.invalidateQueries({ queryKey: ['recent-jobs'] })
    },
    onError: () => toast({ title: 'Error', description: 'Failed to pause job', variant: 'destructive' }),
  })

  const resumeMutation = useMutation({
    mutationFn: (jobId: string) => mirrorApi.resume(jobId),
    onSuccess: () => {
      toast({ title: 'Job resumed', description: 'Mirror job has been resumed' })
      queryClient.invalidateQueries({ queryKey: ['recent-jobs'] })
    },
    onError: () => toast({ title: 'Error', description: 'Failed to resume job', variant: 'destructive' }),
  })

  const cancelMutation = useMutation({
    mutationFn: (jobId: string) => mirrorApi.cancel(jobId),
    onSuccess: () => {
      toast({ title: 'Job cancelled', description: 'Mirror job has been cancelled' })
      queryClient.invalidateQueries({ queryKey: ['recent-jobs'] })
    },
    onError: () => toast({ title: 'Error', description: 'Failed to cancel job', variant: 'destructive' }),
  })

  const getDestinationDisplay = (job: any) => {
    if (job.destination_type === 'local') {
      return job.local_storage_path || 'Local Storage'
    } else if (job.destination_type === 'both') {
      return `${job.target_channel_name || 'Channel'} + Local`
    }
    return job.target_channel_name || 'Target Channel'
  }

  return (
    <div className="rounded-xl bg-card border border-border p-6 shadow-sm">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h3 className="text-lg font-semibold text-foreground flex items-center gap-2">
            <ListTodo className="h-5 w-5 text-primary" />
            Recent Jobs
          </h3>
          <p className="text-sm text-muted-foreground">Your latest mirror activities</p>
        </div>
        <Button variant="ghost" size="sm" className="text-muted-foreground hover:text-foreground">
          View All
        </Button>
      </div>
      
      {isLoading ? (
        <div className="space-y-3">
          {[1, 2, 3].map((i) => (
            <div key={i} className="h-16 bg-secondary rounded-lg animate-pulse"></div>
          ))}
        </div>
      ) : !data?.jobs?.length ? (
        <div className="flex flex-col items-center justify-center py-12 text-center">
          <div className="w-16 h-16 rounded-full bg-secondary flex items-center justify-center mb-4">
            <ListTodo className="h-8 w-8 text-muted-foreground" />
          </div>
          <p className="text-muted-foreground mb-2">No jobs yet</p>
          <p className="text-sm text-muted-foreground">Start your first mirror job!</p>
        </div>
      ) : (
        <div className="space-y-3">
          {data.jobs.map((job: any) => {
            const progress = job.progress?.total > 0
              ? Math.round((job.progress.processed / job.progress.total) * 100)
              : 0
            const config = statusConfig[job.status] || statusConfig.queued
            const StatusIcon = config.icon
            const isActive = ['queued', 'running', 'paused'].includes(job.status)

            return (
              <div key={job.id} className="flex items-start justify-between border-b last:border-0 pb-4 last:pb-0">
                <div className="space-y-1">
                  <div className="flex items-center gap-2">
                    <span className="font-medium">{job.source_channel_name || job.source_channel}</span>
                    <div className={cn("flex items-center gap-1 text-xs px-2 py-0.5 rounded-full", config.color, config.bgColor)}>
                      <StatusIcon className="h-3 w-3" />
                      <span className="capitalize">{job.status}</span>
                    </div>
                  </div>
                  <div className="flex items-center gap-2 text-sm text-muted-foreground">
                    <span className="flex items-center gap-1">
                      <FolderDown className="h-3 w-3" />
                      {getDestinationDisplay(job)}
                    </span>
                    <span>•</span>
                    <span>{job.processed_count} / {job.total_videos} videos</span>
                  </div>
                  {/* Progress Bar */}
                  {(job.status === 'running' || job.status === 'paused') && (
                    <div className="w-[200px] h-1 bg-secondary rounded-full overflow-hidden mt-2">
                       <div 
                         className="h-full bg-primary transition-all duration-500"
                         style={{ width: `${(job.processed_count / job.total_videos) * 100}%` }}
                       />
                    </div>
                  )}
                </div>

                <DropdownMenu>
                  <DropdownMenuTrigger asChild>
                    <Button variant="ghost" size="icon" className="h-8 w-8">
                      <MoreHorizontal className="h-4 w-4" />
                    </Button>
                  </DropdownMenuTrigger>
                  <DropdownMenuContent align="end">
                    <DropdownMenuItem asChild>
                         <Link href={`/dashboard/mirror/${job.id}`}>View Details</Link>
                    </DropdownMenuItem>
                    {job.status === 'running' && (
                      <DropdownMenuItem 
                        onClick={() => pauseMutation.mutate(job.id)}
                        className="cursor-pointer"
                      >
                        <Pause className="h-4 w-4 mr-2" />
                        Pause
                      </DropdownMenuItem>
                    )}
                    {job.status === 'paused' && (
                      <DropdownMenuItem 
                        onClick={() => resumeMutation.mutate(job.id)}
                        className="cursor-pointer"
                      >
                        <Play className="h-4 w-4 mr-2" />
                        Resume
                      </DropdownMenuItem>
                    )}
                    <DropdownMenuItem 
                      onClick={() => cancelMutation.mutate(job.id)}
                      className="cursor-pointer text-destructive focus:text-destructive"
                    >
                      <Square className="h-4 w-4 mr-2" />
                      Cancel
                    </DropdownMenuItem>
                  </DropdownMenuContent>
                </DropdownMenu>
              </div>
            )
          })}
        </div>
      )}
    </div>
  )
}
