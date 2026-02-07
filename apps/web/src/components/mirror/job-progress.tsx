import { Badge } from "@/components/ui/badge"
import { Progress } from "@/components/ui/progress"
import { MirrorJob, MirrorJobStatus } from "@/types"
import { cn } from "@/lib/utils"
import { 
  CheckCircle2, 
  Clock, 
  Play, 
  Pause, 
  XCircle, 
  AlertCircle 
} from "lucide-react"

interface JobProgressProps {
  job: MirrorJob
  className?: string
  showLabel?: boolean
}

export function JobProgress({ job, className, showLabel = true }: JobProgressProps) {
  const progress = job.total_videos > 0 
    ? Math.round((job.processed_count / job.total_videos) * 100)
    : 0

  return (
    <div className={cn("space-y-2", className)}>
      <div className="flex justify-between text-sm">
        {showLabel && (
          <span className="text-muted-foreground">
            Progress ({progress}%)
          </span>
        )}
        <span className="text-muted-foreground ml-auto">
          {job.processed_count} / {job.total_videos} videos
        </span>
      </div>
      <Progress value={progress} className="h-2" />
    </div>
  )
}

interface JobStatusBadgeProps {
  status: MirrorJobStatus
  className?: string
}

export function JobStatusBadge({ status, className }: JobStatusBadgeProps) {
  const config = {
    queued: { color: "bg-yellow-500/10 text-yellow-500 hover:bg-yellow-500/20", icon: Clock },
    running: { color: "bg-blue-500/10 text-blue-500 hover:bg-blue-500/20", icon: Play },
    paused: { color: "bg-orange-500/10 text-orange-500 hover:bg-orange-500/20", icon: Pause },
    completed: { color: "bg-green-500/10 text-green-500 hover:bg-green-500/20", icon: CheckCircle2 },
    failed: { color: "bg-red-500/10 text-red-500 hover:bg-red-500/20", icon: XCircle },
    cancelled: { color: "bg-gray-500/10 text-gray-500 hover:bg-gray-500/20", icon: AlertCircle },
  }

  const { color, icon: Icon } = config[status] || config.queued

  return (
    <Badge variant="secondary" className={cn("gap-1", color, className)}>
      <Icon className="h-3 w-3" />
      <span className="capitalize">{status}</span>
    </Badge>
  )
}
