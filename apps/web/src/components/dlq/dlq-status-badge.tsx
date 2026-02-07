import { Badge } from "@/components/ui/badge"
import { CheckCircle2, XCircle, AlertCircle, RefreshCw, Archive } from "lucide-react"
import { DLQStatus } from "@/types"

interface DLQStatusBadgeProps {
  status: DLQStatus
}

export function DLQStatusBadge({ status }: DLQStatusBadgeProps) {
  switch (status) {
    case 'failed':
      return (
        <Badge variant="destructive" className="flex items-center gap-1">
          <XCircle className="h-3 w-3" /> Failed
        </Badge>
      )
    case 'retrying':
      return (
        <Badge variant="secondary" className="flex items-center gap-1 bg-yellow-500/10 text-yellow-500 hover:bg-yellow-500/20">
          <RefreshCw className="h-3 w-3 animate-spin" /> Retrying
        </Badge>
      )
    case 'resolved':
      return (
        <Badge variant="secondary" className="flex items-center gap-1 bg-green-500/10 text-green-500 hover:bg-green-500/20">
          <CheckCircle2 className="h-3 w-3" /> Resolved
        </Badge>
      )
    case 'abandoned':
      return (
        <Badge variant="outline" className="flex items-center gap-1 text-muted-foreground">
          <Archive className="h-3 w-3" /> Abandoned
        </Badge>
      )
    default:
      return (
        <Badge variant="outline">
          {status}
        </Badge>
      )
  }
}
