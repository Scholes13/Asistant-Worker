"use client"

import { useState } from "react"
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog"
import { Button } from "@/components/ui/button"
import { Checkbox } from "@/components/ui/checkbox"
import { Label } from "@/components/ui/label"
import { DLQEntry } from "@/types"
import { dlqApi } from "@/lib/api"
import { useToast } from "@/hooks/use-toast"
import { Loader2 } from "lucide-react"

interface DLQRetryDialogProps {
  entry: DLQEntry
  open: boolean
  onOpenChange: (open: boolean) => void
  onSuccess: () => void
}

export function DLQRetryDialog({ entry, open, onOpenChange, onSuccess }: DLQRetryDialogProps) {
  const [loading, setLoading] = useState(false)
  const [force, setForce] = useState(false)
  const { toast } = useToast()

  const handleRetry = async () => {
    setLoading(true)
    try {
      await dlqApi.retry(entry.id, force)
      toast({
        title: "Task queued for retry",
        description: "The task has been moved back to the processing queue.",
      })
      onSuccess()
      onOpenChange(false)
    } catch (error: any) {
      toast({
        title: "Retry failed",
        description: error.response?.data?.detail || "Failed to retry task",
        variant: "destructive"
      })
    } finally {
      setLoading(false)
    }
  }

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>Retry Task</DialogTitle>
          <DialogDescription>
            Are you sure you want to retry this task?
          </DialogDescription>
        </DialogHeader>

        <div className="py-4">
          <div className="mb-4 p-3 rounded-md bg-muted text-sm space-y-1">
            <div className="flex justify-between">
              <span className="text-muted-foreground">Task:</span>
              <span className="font-medium">{entry.task_name}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-muted-foreground">Attempts:</span>
              <span className="font-medium">{entry.retry_count} / {entry.max_retries}</span>
            </div>
          </div>

          <div className="flex items-center space-x-2">
            <Checkbox 
              id="force" 
              checked={force} 
              onCheckedChange={(c) => setForce(!!c)} 
            />
            <Label htmlFor="force" className="cursor-pointer">
              Force retry (ignore max retries limit)
            </Label>
          </div>
        </div>

        <DialogFooter>
          <Button variant="outline" onClick={() => onOpenChange(false)} disabled={loading}>
            Cancel
          </Button>
          <Button onClick={handleRetry} disabled={loading}>
            {loading && <Loader2 className="mr-2 h-4 w-4 animate-spin" />}
            Retry Task
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}
