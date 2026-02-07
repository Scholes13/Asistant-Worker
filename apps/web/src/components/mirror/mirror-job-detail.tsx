"use client"

import { useEffect } from "react"
import { useQuery, useQueryClient } from "@tanstack/react-query"
import { mirrorApi } from "@/lib/api"
import { createClient } from "@/lib/supabase/client"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Separator } from "@/components/ui/separator"
import { format } from "date-fns"
import { 
  ArrowLeft, 
  HardDrive, 
  ArrowRight, 
  Calendar,
  MessageSquare,
  Server
} from "lucide-react"
import Link from "next/link"
import { JobProgress, JobStatusBadge } from "./job-progress"
import { ScrollArea } from "@/components/ui/scroll-area"

interface MirrorJobDetailProps {
  jobId: string
}

export function MirrorJobDetail({ jobId }: MirrorJobDetailProps) {
  const queryClient = useQueryClient()
  const supabase = createClient()

  const { data: job, isLoading } = useQuery({
    queryKey: ['mirror-job', jobId],
    queryFn: async () => {
      const response = await mirrorApi.getStatus(jobId)
      return response.data
    },
    staleTime: 1000 // Keep it fresh
  })

  // Realtime subscription
  useEffect(() => {
    const channel = supabase
      .channel(`mirror-job-${jobId}`)
      .on(
        'postgres_changes',
        { 
          event: 'UPDATE', 
          schema: 'public', 
          table: 'mirror_jobs',
          filter: `id=eq.${jobId}`
        },
        (payload) => {
          queryClient.setQueryData(['mirror-job', jobId], payload.new)
        }
      )
      .subscribe()

    return () => {
      supabase.removeChannel(channel)
    }
  }, [jobId, supabase, queryClient])

  if (isLoading) {
    return <div>Loading job details...</div>
  }

  if (!job) {
    return <div>Job not found</div>
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center gap-4">
        <Button variant="ghost" size="icon" asChild>
          <Link href="/dashboard/mirror">
            <ArrowLeft className="h-4 w-4" />
          </Link>
        </Button>
        <div>
          <h2 className="text-2xl font-bold tracking-tight">Mirror Job Details</h2>
          <p className="text-muted-foreground">ID: {jobId}</p>
        </div>
        <div className="ml-auto flex items-center gap-2">
          <JobStatusBadge status={job.status} />
        </div>
      </div>

      <div className="grid gap-6 md:grid-cols-3">
        <Card className="md:col-span-2">
          <CardHeader>
            <CardTitle>Progress</CardTitle>
            <CardDescription>Real-time processing status</CardDescription>
          </CardHeader>
          <CardContent className="space-y-6">
            <JobProgress job={job} />
            
            <div className="grid grid-cols-2 gap-4 pt-4">
              <div className="space-y-1">
                <span className="text-sm text-muted-foreground">Current Video</span>
                <p className="font-medium truncate" title={job.current_video_title}>
                  {job.current_video_title || 'Waiting...'}
                </p>
              </div>
              <div className="space-y-1">
                <span className="text-sm text-muted-foreground">Error Message</span>
                <p className="font-medium text-destructive truncate" title={job.error_message}>
                  {job.error_message || '-'}
                </p>
              </div>
            </div>

            <div className="grid grid-cols-3 gap-4 pt-4 border-t">
              <div className="text-center">
                <span className="text-2xl font-bold text-green-500">{job.success_count}</span>
                <p className="text-xs text-muted-foreground">Success</p>
              </div>
              <div className="text-center">
                <span className="text-2xl font-bold text-red-500">{job.failed_count}</span>
                <p className="text-xs text-muted-foreground">Failed</p>
              </div>
              <div className="text-center">
                <span className="text-2xl font-bold text-blue-500">{job.total_videos}</span>
                <p className="text-xs text-muted-foreground">Total</p>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Configuration</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="space-y-2">
              <div className="flex items-center gap-2 text-sm text-muted-foreground">
                <ArrowRight className="h-4 w-4" /> Source Channel
              </div>
              <div className="font-medium p-2 bg-muted rounded-md text-sm break-all">
                {job.source_channel_name || job.source_channel}
              </div>
            </div>

            <div className="space-y-2">
              <div className="flex items-center gap-2 text-sm text-muted-foreground">
                <ArrowLeft className="h-4 w-4" /> Destination
              </div>
              <div className="font-medium p-2 bg-muted rounded-md text-sm break-all">
                {job.destination_type === 'download_only' ? (
                  <span className="flex items-center gap-1">
                     <HardDrive className="h-3 w-3" /> Local Storage
                  </span>
                ) : (
                  job.target_channel_name || job.target_channel
                )}
              </div>
            </div>

            <Separator />

            <div className="space-y-2 text-sm">
              <div className="flex justify-between">
                <span className="text-muted-foreground flex items-center gap-1">
                  <Calendar className="h-3 w-3" /> Created
                </span>
                <span>{format(new Date(job.created_at), 'PP p')}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-muted-foreground flex items-center gap-1">
                  <Server className="h-3 w-3" /> Type
                </span>
                <span className="capitalize">{job.destination_type.replace('_', ' ')}</span>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

    </div>
  )
}
