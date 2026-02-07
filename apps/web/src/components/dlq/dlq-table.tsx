"use client"

import { useState } from "react"
import { useQuery } from "@tanstack/react-query"
import { DLQEntry, DLQStatus } from "@/types"
import { dlqApi } from "@/lib/api"
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select"
import { DLQStatusBadge } from "./dlq-status-badge"
import { formatDistanceToNow } from "date-fns"
import { Loader2, RefreshCw, Eye, Trash2 } from "lucide-react"
import { DLQEntryDetails } from "./dlq-entry-details"
import { DLQRetryDialog } from "./dlq-retry-dialog"
import { useToast } from "@/hooks/use-toast"

interface DLQTableProps {
  initialStatus?: DLQStatus
}

export function DLQTable({ initialStatus }: DLQTableProps) {
  const [page, setPage] = useState(1)
  const [status, setStatus] = useState<DLQStatus | 'all'>(initialStatus || 'all')
  const [selectedEntry, setSelectedEntry] = useState<DLQEntry | null>(null)
  const [retryEntry, setRetryEntry] = useState<DLQEntry | null>(null)
  const { toast } = useToast()

  const { data, isLoading, refetch } = useQuery({
    queryKey: ['dlq-entries', page, status],
    queryFn: () => dlqApi.getEntries({
      page,
      page_size: 10,
      status: status === 'all' ? undefined : status
    }),
    refetchInterval: 10000
  })

  const handleDelete = async (id: string) => {
    try {
      await dlqApi.delete(id)
      toast({
        title: "Entry deleted",
        description: "The DLQ entry has been removed permanently.",
      })
      refetch()
    } catch (error) {
      toast({
        title: "Error",
        description: "Failed to delete entry",
        variant: "destructive"
      })
    }
  }

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <Select value={status} onValueChange={(v) => setStatus(v as any)}>
            <SelectTrigger className="w-[180px]">
              <SelectValue placeholder="Filter by status" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="all">All Statuses</SelectItem>
              <SelectItem value="failed">Failed</SelectItem>
              <SelectItem value="retrying">Retrying</SelectItem>
              <SelectItem value="abandoned">Abandoned</SelectItem>
              <SelectItem value="resolved">Resolved</SelectItem>
            </SelectContent>
          </Select>
          <Button variant="outline" size="icon" onClick={() => refetch()} title="Refresh">
            <RefreshCw className={`h-4 w-4 ${isLoading ? 'animate-spin' : ''}`} />
          </Button>
        </div>
        <div className="text-sm text-muted-foreground">
          Total: {data?.data?.total || 0}
        </div>
      </div>

      <div className="rounded-md border overflow-x-auto">
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead>Task</TableHead>
              <TableHead>Error</TableHead>
              <TableHead>Retry Count</TableHead>
              <TableHead>Status</TableHead>
              <TableHead>Created</TableHead>
              <TableHead className="text-right">Actions</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {isLoading && !data ? (
              <TableRow>
                <TableCell colSpan={6} className="h-24 text-center">
                  <Loader2 className="h-6 w-6 animate-spin mx-auto" />
                </TableCell>
              </TableRow>
            ) : data?.data?.entries?.length === 0 ? (
              <TableRow>
                <TableCell colSpan={6} className="h-24 text-center text-muted-foreground">
                  No dead letter queue entries found
                </TableCell>
              </TableRow>
            ) : (
              data?.data?.entries.map((entry: DLQEntry) => (
                <TableRow key={entry.id}>
                  <TableCell className="font-medium">
                    <div className="flex flex-col">
                      <span>{entry.task_name}</span>
                      <span className="text-xs text-muted-foreground truncate max-w-[200px]">
                        {entry.job_id || 'No Job ID'}
                      </span>
                    </div>
                  </TableCell>
                  <TableCell>
                    <div className="flex flex-col max-w-[300px]">
                      <span className="font-medium truncate" title={entry.error_type}>
                        {entry.error_type}
                      </span>
                      <span className="text-xs text-muted-foreground truncate" title={entry.error_message}>
                        {entry.error_message}
                      </span>
                    </div>
                  </TableCell>
                  <TableCell>
                    {entry.retry_count} / {entry.max_retries}
                  </TableCell>
                  <TableCell>
                    <DLQStatusBadge status={entry.status} />
                  </TableCell>
                  <TableCell className="text-sm text-muted-foreground whitespace-nowrap">
                    {formatDistanceToNow(new Date(entry.created_at), { addSuffix: true })}
                  </TableCell>
                  <TableCell className="text-right">
                    <div className="flex items-center justify-end gap-2">
                      <Button
                        variant="ghost"
                        size="icon"
                        onClick={() => setSelectedEntry(entry)}
                        title="View Details"
                      >
                        <Eye className="h-4 w-4" />
                      </Button>
                      
                      {entry.status === 'failed' && (
                        <Button
                          variant="ghost"
                          size="icon"
                          onClick={() => setRetryEntry(entry)}
                          title="Retry"
                        >
                          <RefreshCw className="h-4 w-4" />
                        </Button>
                      )}
                      
                      {(entry.status === 'resolved' || entry.status === 'abandoned') && (
                        <Button
                          variant="ghost"
                          size="icon"
                          className="text-destructive hover:text-destructive hover:bg-destructive/10"
                          onClick={() => handleDelete(entry.id)}
                          title="Delete"
                        >
                          <Trash2 className="h-4 w-4" />
                        </Button>
                      )}
                    </div>
                  </TableCell>
                </TableRow>
              ))
            )}
          </TableBody>
        </Table>
      </div>

      {data?.data && (
        <div className="flex items-center justify-end space-x-2">
          <Button
            variant="outline"
            size="sm"
            onClick={() => setPage((p) => Math.max(1, p - 1))}
            disabled={page === 1}
          >
            Previous
          </Button>
          <div className="text-sm text-muted-foreground">
            Page {page} of {Math.ceil((data.data.total || 0) / 10)}
          </div>
          <Button
            variant="outline"
            size="sm"
            onClick={() => setPage((p) => p + 1)}
            disabled={page >= Math.ceil((data.data.total || 0) / 10)}
          >
            Next
          </Button>
        </div>
      )}

      {selectedEntry && (
        <DLQEntryDetails
          entry={selectedEntry}
          open={!!selectedEntry}
          onOpenChange={(open) => !open && setSelectedEntry(null)}
        />
      )}

      {retryEntry && (
        <DLQRetryDialog
          entry={retryEntry}
          open={!!retryEntry}
          onOpenChange={(open) => !open && setRetryEntry(null)}
          onSuccess={() => {
            setRetryEntry(null)
            refetch()
          }}
        />
      )}
    </div>
  )
}
