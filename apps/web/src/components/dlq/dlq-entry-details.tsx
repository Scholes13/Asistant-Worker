"use client"

import {
  Sheet,
  SheetContent,
  SheetDescription,
  SheetHeader,
  SheetTitle,
} from "@/components/ui/sheet"
import { DLQEntry } from "@/types"
import { DLQStatusBadge } from "./dlq-status-badge"
import { ScrollArea } from "@/components/ui/scroll-area"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { format } from "date-fns"

interface DLQEntryDetailsProps {
  entry: DLQEntry
  open: boolean
  onOpenChange: (open: boolean) => void
}

export function DLQEntryDetails({ entry, open, onOpenChange }: DLQEntryDetailsProps) {
  return (
    <Sheet open={open} onOpenChange={onOpenChange}>
      <SheetContent className="w-[600px] sm:w-[540px]">
        <SheetHeader>
          <div className="flex items-center justify-between">
            <SheetTitle>Task Details</SheetTitle>
            <DLQStatusBadge status={entry.status} />
          </div>
          <SheetDescription>
            ID: {entry.id}
          </SheetDescription>
        </SheetHeader>

        <div className="mt-6 flex flex-col gap-4 h-[calc(100vh-120px)]">
          <div className="grid grid-cols-2 gap-4 text-sm">
            <div>
              <span className="text-muted-foreground block">Task Name</span>
              <span className="font-medium">{entry.task_name}</span>
            </div>
            <div>
              <span className="text-muted-foreground block">Created At</span>
              <span className="font-medium">{format(new Date(entry.created_at), 'PPpp')}</span>
            </div>
            <div>
              <span className="text-muted-foreground block">Job ID</span>
              <span className="font-medium font-mono text-xs">{entry.job_id || 'N/A'}</span>
            </div>
            <div>
              <span className="text-muted-foreground block">Worker ID</span>
              <span className="font-medium font-mono text-xs">{entry.worker_id || 'N/A'}</span>
            </div>
          </div>

          <div className="p-4 rounded-md border bg-red-50 dark:bg-red-900/10 border-red-200 dark:border-red-900/20">
            <h4 className="font-semibold text-red-700 dark:text-red-400 mb-1">
              {entry.error_type}
            </h4>
            <p className="text-sm text-red-600 dark:text-red-300">
              {entry.error_message}
            </p>
          </div>

          <Tabs defaultValue="traceback" className="flex-1 flex flex-col">
            <TabsList>
              <TabsTrigger value="traceback">Traceback</TabsTrigger>
              <TabsTrigger value="args">Arguments</TabsTrigger>
              <TabsTrigger value="context">Context</TabsTrigger>
            </TabsList>
            
            <TabsContent value="traceback" className="flex-1 min-h-0 border rounded-md mt-2">
              <ScrollArea className="h-full p-4">
                <pre className="text-xs font-mono whitespace-pre-wrap text-muted-foreground">
                  {entry.error_traceback || 'No traceback available'}
                </pre>
              </ScrollArea>
            </TabsContent>
            
            <TabsContent value="args" className="flex-1 min-h-0 border rounded-md mt-2">
              <ScrollArea className="h-full p-4">
                <pre className="text-xs font-mono whitespace-pre-wrap text-muted-foreground">
                  {JSON.stringify({ 
                    args: entry.task_args, 
                    kwargs: entry.task_kwargs 
                  }, null, 2)}
                </pre>
              </ScrollArea>
            </TabsContent>

            <TabsContent value="context" className="flex-1 min-h-0 border rounded-md mt-2">
              <ScrollArea className="h-full p-4">
                <pre className="text-xs font-mono whitespace-pre-wrap text-muted-foreground">
                  {JSON.stringify(entry.source_data || {}, null, 2)}
                </pre>
              </ScrollArea>
            </TabsContent>
          </Tabs>
        </div>
      </SheetContent>
    </Sheet>
  )
}
