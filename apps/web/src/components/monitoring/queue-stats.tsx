'use client'

import { useEffect } from 'react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { 
  BarChart4, 
  ArrowUpRight, 
  ArrowDownRight, 
  Clock, 
  Layers,
  CheckCircle2,
  XCircle,
  Play,
  Download,
  Upload,
  File,
  Timer
} from 'lucide-react'

interface QueueMetrics {
  queue_name: string
  pending_count: number
  active_count: number
  failed_count: number
  completed_count: number
  processing_rate?: number
  average_task_duration?: number
  
  // Network metrics (NEW)
  download_speed_mbps?: number
  upload_speed_mbps?: number
  avg_download_speed_mbps?: number
  avg_upload_speed_mbps?: number
  total_bytes_downloaded?: number
  total_bytes_uploaded?: number
  
  // Current task (NEW)
  current_file?: string
  current_file_size_mb?: number
  current_progress_percent?: number
  estimated_time_remaining_seconds?: number
  
  measured_at: string
}

interface QueueStatsProps {
  queues: QueueMetrics[]
}

// Helper function to format bytes to human-readable
function formatBytes(bytes: number): string {
  if (bytes === 0) return '0 B'
  const k = 1024
  const sizes = ['B', 'KB', 'MB', 'GB', 'TB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return `${(bytes / Math.pow(k, i)).toFixed(2)} ${sizes[i]}`
}

// Helper function to format duration (seconds to human-readable)
function formatDuration(seconds: number): string {
  if (seconds < 60) return `${Math.round(seconds)}s`
  if (seconds < 3600) {
    const mins = Math.floor(seconds / 60)
    const secs = Math.round(seconds % 60)
    return `${mins}m ${secs}s`
  }
  const hours = Math.floor(seconds / 3600)
  const mins = Math.floor((seconds % 3600) / 60)
  return `${hours}h ${mins}m`
}

export function QueueStats({ queues }: QueueStatsProps) {
  // Debug: Log queue data to console
  useEffect(() => {
    if (queues && queues.length > 0) {
      console.log('Queue Metrics Data:', queues)
      queues.forEach(q => {
        console.log(`${q.queue_name} - Active: ${q.active_count}, Download Speed: ${q.download_speed_mbps}, Upload Speed: ${q.upload_speed_mbps}`)
      })
    }
  }, [queues])

  if (!queues || queues.length === 0) {
    return (
      <div className="text-center py-8 text-muted-foreground bg-secondary/10 rounded-xl border border-dashed">
        <Layers className="w-8 h-8 mx-auto mb-2 opacity-50" />
        <p>No queue metrics available</p>
      </div>
    )
  }

  return (
    <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
      {queues.map((queue) => (
        <Card key={queue.queue_name} className="overflow-hidden">
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2 bg-secondary/10">
            <CardTitle className="text-sm font-medium capitalize">
              {queue.queue_name} Queue
            </CardTitle>
            <BarChart4 className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent className="pt-4">
            <div className="flex flex-col gap-4">
              {/* Main Counts */}
              <div className="grid grid-cols-2 gap-4">
                <div className="space-y-1">
                  <p className="text-xs text-muted-foreground flex items-center gap-1">
                    <Clock className="w-3 h-3 text-orange-500" /> Pending
                  </p>
                  <p className="text-2xl font-bold">{queue.pending_count}</p>
                </div>
                <div className="space-y-1">
                  <p className="text-xs text-muted-foreground flex items-center gap-1">
                    <Play className="w-3 h-3 text-blue-500" /> Active
                  </p>
                  <p className="text-2xl font-bold">{queue.active_count}</p>
                </div>
              </div>

              <div className="h-px bg-border" />

              {/* Stats */}
              <div className="space-y-2">
                <div className="flex items-center justify-between text-xs">
                  <span className="text-muted-foreground">Process Rate</span>
                  <span className="font-mono">{queue.processing_rate || 0} tasks/m</span>
                </div>
                <div className="flex items-center justify-between text-xs">
                  <span className="text-muted-foreground">Avg Duration</span>
                  <span className="font-mono">{queue.average_task_duration || 0}s</span>
                </div>
              </div>

              {/* Totals */}
              <div className="flex items-center justify-between text-xs bg-secondary/30 p-2 rounded-lg">
                <div className="flex items-center gap-1.5">
                  <span className="w-2 h-2 rounded-full bg-green-500" />
                  <span className="text-muted-foreground">Ok:</span>
                  <span className="font-medium">{queue.completed_count}</span>
                </div>
                <div className="flex items-center gap-1.5">
                  <span className="w-2 h-2 rounded-full bg-red-500" />
                  <span className="text-muted-foreground">Err:</span>
                  <span className="font-medium">{queue.failed_count}</span>
                </div>
              </div>

              {/* Network Speed Metrics (Only for active queues) */}
              {queue.active_count > 0 && (queue.download_speed_mbps || queue.upload_speed_mbps) && (
                <>
                  <div className="h-px bg-border" />
                  
                  <div className="space-y-2">
                    <p className="text-xs font-medium text-muted-foreground">Network Activity</p>
                    
                    {/* Download Speed */}
                    {queue.download_speed_mbps !== undefined && queue.download_speed_mbps > 0 && (
                      <div className="flex items-center justify-between text-xs">
                        <div className="flex items-center gap-1.5 text-muted-foreground">
                          <Download className="w-3 h-3 text-green-500" />
                          <span>Download</span>
                        </div>
                        <span className="font-mono font-medium text-green-600 dark:text-green-400">
                          {queue.download_speed_mbps.toFixed(2)} Mbps
                        </span>
                      </div>
                    )}

                    {/* Upload Speed */}
                    {queue.upload_speed_mbps !== undefined && queue.upload_speed_mbps > 0 && (
                      <div className="flex items-center justify-between text-xs">
                        <div className="flex items-center gap-1.5 text-muted-foreground">
                          <Upload className="w-3 h-3 text-blue-500" />
                          <span>Upload</span>
                        </div>
                        <span className="font-mono font-medium text-blue-600 dark:text-blue-400">
                          {queue.upload_speed_mbps.toFixed(2)} Mbps
                        </span>
                      </div>
                    )}

                    {/* Current File Progress */}
                    {queue.current_file && (
                      <>
                        <div className="h-px bg-border mt-2" />
                        <div className="space-y-1.5">
                          <div className="flex items-center gap-1.5 text-xs text-muted-foreground">
                            <File className="w-3 h-3 text-purple-500" />
                            <span className="truncate flex-1" title={queue.current_file}>
                              {queue.current_file.length > 30 
                                ? `${queue.current_file.substring(0, 27)}...` 
                                : queue.current_file
                              }
                            </span>
                          </div>
                          
                          {/* Progress Bar */}
                          {queue.current_progress_percent !== undefined && (
                            <div className="space-y-1">
                              <div className="flex items-center justify-between text-xs">
                                <span className="text-muted-foreground">Progress</span>
                                <span className="font-mono font-medium">
                                  {queue.current_progress_percent.toFixed(1)}%
                                </span>
                              </div>
                              <div className="h-1.5 bg-secondary rounded-full overflow-hidden">
                                <div 
                                  className="h-full bg-gradient-to-r from-blue-500 to-purple-500 transition-all duration-500"
                                  style={{ width: `${queue.current_progress_percent}%` }}
                                />
                              </div>
                            </div>
                          )}

                          {/* ETA */}
                          {queue.estimated_time_remaining_seconds !== undefined && queue.estimated_time_remaining_seconds > 0 && (
                            <div className="flex items-center justify-between text-xs">
                              <div className="flex items-center gap-1.5 text-muted-foreground">
                                <Timer className="w-3 h-3 text-orange-500" />
                                <span>ETA</span>
                              </div>
                              <span className="font-mono font-medium">
                                {formatDuration(queue.estimated_time_remaining_seconds)}
                              </span>
                            </div>
                          )}

                          {/* File Size */}
                          {queue.current_file_size_mb !== undefined && (
                            <div className="flex items-center justify-between text-xs">
                              <span className="text-muted-foreground">Size</span>
                              <span className="font-mono">
                                {queue.current_file_size_mb.toFixed(2)} MB
                              </span>
                            </div>
                          )}
                        </div>
                      </>
                    )}

                    {/* Session Totals */}
                    {(queue.total_bytes_downloaded || queue.total_bytes_uploaded) && (
                      <>
                        <div className="h-px bg-border mt-2" />
                        <div className="bg-secondary/20 p-2 rounded-lg space-y-1">
                          <p className="text-xs font-medium text-muted-foreground mb-1">Session Totals</p>
                          {queue.total_bytes_downloaded !== undefined && queue.total_bytes_downloaded > 0 && (
                            <div className="flex items-center justify-between text-xs">
                              <span className="text-muted-foreground">Downloaded</span>
                              <span className="font-mono">{formatBytes(queue.total_bytes_downloaded)}</span>
                            </div>
                          )}
                          {queue.total_bytes_uploaded !== undefined && queue.total_bytes_uploaded > 0 && (
                            <div className="flex items-center justify-between text-xs">
                              <span className="text-muted-foreground">Uploaded</span>
                              <span className="font-mono">{formatBytes(queue.total_bytes_uploaded)}</span>
                            </div>
                          )}
                        </div>
                      </>
                    )}
                  </div>
                </>
              )}
            </div>
          </CardContent>
        </Card>
      ))}
    </div>
  )
}
