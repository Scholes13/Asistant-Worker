'use client'

import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { mirrorApi } from '@/lib/api'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Progress } from '@/components/ui/progress'
import { cn } from '@/lib/utils'
import { Pause, Play, X } from 'lucide-react'
import Link from 'next/link'

const statusColors: Record<string, string> = {
  queued: 'bg-yellow-500',
  running: 'bg-blue-500',
  paused: 'bg-orange-500',
  completed: 'bg-green-500',
  failed: 'bg-red-500',
  cancelled: 'bg-gray-500',
}

export function MirrorJobsList() {
  const queryClient = useQueryClient()

  const { data, isLoading } = useQuery({
    queryKey: ['mirror-jobs'],
    queryFn: async () => {
      const response = await mirrorApi.list()
      return response.data
    },
    refetchInterval: 5000, // Refetch every 5 seconds
  })

  const pauseMutation = useMutation({
    mutationFn: (jobId: string) => mirrorApi.pause(jobId),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['mirror-jobs'] }),
  })

  const resumeMutation = useMutation({
    mutationFn: (jobId: string) => mirrorApi.resume(jobId),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['mirror-jobs'] }),
  })

  const cancelMutation = useMutation({
    mutationFn: (jobId: string) => mirrorApi.cancel(jobId),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['mirror-jobs'] }),
  })

  if (isLoading) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>Mirror Jobs</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="text-center py-4 text-muted-foreground">Loading...</div>
        </CardContent>
      </Card>
    )
  }

  if (!data?.jobs?.length) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>Mirror Jobs</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="text-center py-4 text-muted-foreground">
            No mirror jobs yet
          </div>
        </CardContent>
      </Card>
    )
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>Mirror Jobs</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="space-y-4">
          {data.jobs.map((job: any) => {
            const progress = job.progress?.total > 0
              ? (job.progress.processed / job.progress.total) * 100
              : 0
            const isActive = ['queued', 'running', 'paused'].includes(job.status)

            return (
              <div key={job.id} className="border rounded-lg p-4 space-y-3">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <div className={cn("w-2 h-2 rounded-full", statusColors[job.status])} />
                    <span className="font-medium capitalize">{job.status}</span>
                  </div>
                  {isActive && (
                    <div className="flex gap-1">
                      {job.status === 'running' && (
                        <Button
                          size="icon"
                          variant="ghost"
                          title="Pause"
                          onClick={() => pauseMutation.mutate(job.id)}
                        >
                          <Pause className="h-4 w-4" />
                        </Button>
                      )}
                      {job.status === 'paused' && (
                        <Button
                          size="icon"
                          variant="ghost"
                          title="Resume"
                          onClick={() => resumeMutation.mutate(job.id)}
                        >
                          <Play className="h-4 w-4" />
                        </Button>
                      )}
                      <Button
                        size="icon"
                        variant="ghost"
                        title="Cancel"
                        className="text-red-500 hover:text-red-600 hover:bg-red-500/10"
                        onClick={() => cancelMutation.mutate(job.id)}
                      >
                        <X className="h-4 w-4" />
                      </Button>
                    </div>
                  )}
                </div>

                <div className="space-y-1">
                  <div className="flex justify-between text-sm">
                    <div className="flex flex-col">
                       <span className="text-muted-foreground truncate max-w-[200px]" title={job.source_channel_name}>
                        From: {job.source_channel_name || '...'}
                      </span>
                      <span className="text-muted-foreground truncate max-w-[200px]" title={job.target_channel_name}>
                        To: {job.target_channel_name || '...'}
                      </span>
                    </div>
                    <span>{Math.round(progress)}%</span>
                  </div>
                  <Progress value={progress} className="h-1.5" />
                  <div className="flex justify-between text-xs text-muted-foreground">
                     <span>{job.processed_count} / {job.total_videos} videos</span>
                     <Link href={`/dashboard/mirror/${job.id}`} className="hover:underline text-primary">
                        View Details
                     </Link>
                  </div>
                </div>
              </div>
            )
          })}
        </div>
      </CardContent>
    </Card>
  )
}
