'use client'

import { useState } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { syncApi, workerApi } from '@/lib/api'
import { DestinationType, TelegramWorker } from '@/types'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { RadioGroup, RadioGroupItem } from '@/components/ui/radio-group'
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select'
import {
  Collapsible,
  CollapsibleContent,
  CollapsibleTrigger,
} from '@/components/ui/collapsible'
import { useToast } from '@/hooks/use-toast'
import { 
  Send, 
  HardDrive, 
  ChevronDown, 
  ChevronUp,
  Bot,
  Loader2,
  RefreshCw
} from 'lucide-react'

export function SyncRuleForm() {
  const [sourceChannel, setSourceChannel] = useState('')
  const [targetChannel, setTargetChannel] = useState('')
  const [destinationType, setDestinationType] = useState<DestinationType>('telegram')
  const [localStoragePath, setLocalStoragePath] = useState('')
  const [downloadWorkerId, setDownloadWorkerId] = useState<string>('')
  const [uploadWorkerId, setUploadWorkerId] = useState<string>('')
  const [showAdvanced, setShowAdvanced] = useState(false)
  
  const { toast } = useToast()
  const queryClient = useQueryClient()

  // Fetch available workers
  const { data: workersData, isLoading: workersLoading } = useQuery({
    queryKey: ['workers'],
    queryFn: async () => {
      const response = await workerApi.list()
      return response.data as TelegramWorker[]
    },
    staleTime: 60 * 1000,
  })

  const workers = workersData?.filter(w => w.is_active) || []

  const mutation = useMutation({
    mutationFn: async () => {
      const response = await syncApi.add({
        source_channel: sourceChannel,
        target_channel: destinationType !== 'local' ? targetChannel : undefined,
        destination_type: destinationType,
        local_storage_path: destinationType === 'local' || destinationType === 'both' ? localStoragePath : undefined,
        download_worker_id: downloadWorkerId || undefined,
        upload_worker_id: destinationType === 'telegram' || destinationType === 'both' ? (uploadWorkerId || undefined) : undefined,
      })
      return response.data
    },
    onSuccess: () => {
      toast({
        title: 'Sync rule created',
        description: 'New videos will be automatically synced',
      })
      setSourceChannel('')
      setTargetChannel('')
      setLocalStoragePath('')
      setDownloadWorkerId('')
      setUploadWorkerId('')
      queryClient.invalidateQueries({ queryKey: ['sync-rules'] })
    },
    onError: (error: any) => {
      toast({
        title: 'Error',
        description: error.response?.data?.detail || 'Failed to create sync rule',
        variant: 'destructive',
      })
    },
  })

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    
    if (!sourceChannel) {
      toast({ title: 'Error', description: 'Source channel is required', variant: 'destructive' })
      return
    }
    
    if ((destinationType === 'telegram' || destinationType === 'both') && !targetChannel) {
      toast({ title: 'Error', description: 'Target channel is required for Telegram destination', variant: 'destructive' })
      return
    }
    
    if ((destinationType === 'local' || destinationType === 'both') && !localStoragePath) {
      toast({ title: 'Error', description: 'Local storage path is required', variant: 'destructive' })
      return
    }
    
    mutation.mutate()
  }

  const needsTargetChannel = destinationType === 'telegram' || destinationType === 'both'
  const needsLocalPath = destinationType === 'local' || destinationType === 'both'
  const needsUploadWorker = destinationType === 'telegram' || destinationType === 'both'

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <RefreshCw className="h-5 w-5" />
          Create Sync Rule
        </CardTitle>
        <CardDescription>
          Automatically sync new videos from source to destination
        </CardDescription>
      </CardHeader>
      <CardContent>
        <form onSubmit={handleSubmit} className="space-y-6">
          {/* Source Channel */}
          <div className="space-y-2">
            <Label htmlFor="source">Source Channel</Label>
            <Input
              id="source"
              placeholder="@channel_name or -100123456789"
              value={sourceChannel}
              onChange={(e) => setSourceChannel(e.target.value)}
              required
            />
            <p className="text-xs text-muted-foreground">
              Channel to monitor for new videos
            </p>
          </div>

          {/* Destination Type */}
          <div className="space-y-3">
            <Label>Destination</Label>
            <RadioGroup
              value={destinationType}
              onValueChange={(value: string) => setDestinationType(value as DestinationType)}
              className="grid grid-cols-3 gap-4"
            >
              <Label
                htmlFor="sync-dest-telegram"
                className={`flex flex-col items-center justify-between rounded-md border-2 p-4 cursor-pointer hover:bg-accent ${
                  destinationType === 'telegram' ? 'border-primary bg-primary/5' : 'border-muted'
                }`}
              >
                <RadioGroupItem value="telegram" id="sync-dest-telegram" className="sr-only" />
                <Send className="h-6 w-6 mb-2" />
                <span className="text-sm font-medium">Telegram</span>
              </Label>
              
              <Label
                htmlFor="sync-dest-local"
                className={`flex flex-col items-center justify-between rounded-md border-2 p-4 cursor-pointer hover:bg-accent ${
                  destinationType === 'local' ? 'border-primary bg-primary/5' : 'border-muted'
                }`}
              >
                <RadioGroupItem value="local" id="sync-dest-local" className="sr-only" />
                <HardDrive className="h-6 w-6 mb-2" />
                <span className="text-sm font-medium">Local</span>
              </Label>
              
              <Label
                htmlFor="sync-dest-both"
                className={`flex flex-col items-center justify-between rounded-md border-2 p-4 cursor-pointer hover:bg-accent ${
                  destinationType === 'both' ? 'border-primary bg-primary/5' : 'border-muted'
                }`}
              >
                <RadioGroupItem value="both" id="sync-dest-both" className="sr-only" />
                <div className="flex gap-1 mb-2">
                  <Send className="h-5 w-5" />
                  <HardDrive className="h-5 w-5" />
                </div>
                <span className="text-sm font-medium">Both</span>
              </Label>
            </RadioGroup>
          </div>

          {/* Target Channel (conditional) */}
          {needsTargetChannel && (
            <div className="space-y-2">
              <Label htmlFor="target">Target Channel</Label>
              <Input
                id="target"
                placeholder="@channel_name or -100123456789"
                value={targetChannel}
                onChange={(e) => setTargetChannel(e.target.value)}
                required={needsTargetChannel}
              />
            </div>
          )}

          {/* Local Storage Path (conditional) */}
          {needsLocalPath && (
            <div className="space-y-2">
              <Label htmlFor="sync_local_path">Local Storage Path</Label>
              <Input
                id="sync_local_path"
                placeholder="/path/to/storage or C:\Videos\Sync"
                value={localStoragePath}
                onChange={(e) => setLocalStoragePath(e.target.value)}
                required={needsLocalPath}
              />
            </div>
          )}

          {/* Advanced Options */}
          <Collapsible open={showAdvanced} onOpenChange={setShowAdvanced}>
            <CollapsibleTrigger asChild>
              <Button type="button" variant="ghost" className="w-full justify-between">
                <span className="flex items-center gap-2">
                  <Bot className="h-4 w-4" />
                  Worker Selection
                </span>
                {showAdvanced ? <ChevronUp className="h-4 w-4" /> : <ChevronDown className="h-4 w-4" />}
              </Button>
            </CollapsibleTrigger>
            <CollapsibleContent className="space-y-4 pt-4">
              {workersLoading ? (
                <div className="flex items-center justify-center py-4">
                  <Loader2 className="h-4 w-4 animate-spin mr-2" />
                  <span className="text-sm text-muted-foreground">Loading workers...</span>
                </div>
              ) : workers.length === 0 ? (
                <div className="text-center py-4 text-sm text-muted-foreground">
                  No workers configured.
                </div>
              ) : (
                <>
                  <div className="space-y-2">
                    <Label htmlFor="sync_download_worker">Download Worker</Label>
                    <Select value={downloadWorkerId} onValueChange={setDownloadWorkerId}>
                      <SelectTrigger>
                        <SelectValue placeholder="Auto-select" />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="">Auto-select</SelectItem>
                        {workers.map((worker) => (
                          <SelectItem key={worker.id} value={worker.id}>
                            {worker.name}
                          </SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                  </div>

                  {needsUploadWorker && (
                    <div className="space-y-2">
                      <Label htmlFor="sync_upload_worker">Upload Worker</Label>
                      <Select value={uploadWorkerId} onValueChange={setUploadWorkerId}>
                        <SelectTrigger>
                          <SelectValue placeholder="Auto-select" />
                        </SelectTrigger>
                        <SelectContent>
                          <SelectItem value="">Auto-select</SelectItem>
                          {workers.map((worker) => (
                            <SelectItem key={worker.id} value={worker.id}>
                              {worker.name}
                            </SelectItem>
                          ))}
                        </SelectContent>
                      </Select>
                    </div>
                  )}
                </>
              )}
            </CollapsibleContent>
          </Collapsible>

          <Button type="submit" className="w-full" disabled={mutation.isPending}>
            {mutation.isPending ? (
              <>
                <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                Creating...
              </>
            ) : (
              'Create Sync Rule'
            )}
          </Button>
        </form>
      </CardContent>
    </Card>
  )
}
