'use client'

import { useState } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { mirrorApi, workerApi } from '@/lib/api'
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
import { FolderPicker } from '@/components/ui/folder-picker'
import { 
  Send, 
  HardDrive, 
  Download, 
  ChevronDown, 
  ChevronUp,
  Bot,
  Loader2,
  Copy,
  FolderOpen
} from 'lucide-react'

export function MirrorForm() {
  const [sourceChannel, setSourceChannel] = useState('')
  const [targetChannel, setTargetChannel] = useState('')
  const [destinationType, setDestinationType] = useState<DestinationType>('telegram')
  const [localStoragePath, setLocalStoragePath] = useState('F:/Project/Moviestream/temp')
  const [downloadWorkerId, setDownloadWorkerId] = useState<string>('auto')
  const [uploadWorkerId, setUploadWorkerId] = useState<string>('auto')
  const [showAdvanced, setShowAdvanced] = useState(false)
  const [showFolderPicker, setShowFolderPicker] = useState(false)
  
  const { toast } = useToast()
  const queryClient = useQueryClient()

  // Fetch available workers
  const { data: workersData, isLoading: workersLoading } = useQuery({
    queryKey: ['workers'],
    queryFn: async () => {
      const response = await workerApi.list()
      // API returns {workers: [...], total: N} or just [...]
      const data = response.data
      if (data && typeof data === 'object' && 'workers' in data) {
        return data.workers as TelegramWorker[]
      }
      return (Array.isArray(data) ? data : []) as TelegramWorker[]
    },
    staleTime: 60 * 1000, // 1 minute
  })

  const workers = Array.isArray(workersData) ? workersData.filter(w => w.is_active) : []
  const connectedWorkers = workers.filter(w => w.status === 'connected')
  
  // Debug
  console.log('Workers loaded:', { 
    raw: workersData, 
    filtered: workers, 
    connected: connectedWorkers,
    loading: workersLoading 
  })

  const mutation = useMutation({
    mutationFn: async () => {
      const response = await mirrorApi.start({
        source_channel: sourceChannel,
        target_channel: destinationType !== 'download_only' && destinationType !== 'local' ? targetChannel : undefined,
        options: {
          media_type: 'video',
        },
        destination_type: destinationType,
        local_storage_path: destinationType === 'local' || destinationType === 'both' ? localStoragePath : undefined,
        download_worker_id: downloadWorkerId !== 'auto' ? downloadWorkerId : undefined,
        upload_worker_id: destinationType === 'telegram' || destinationType === 'both' 
          ? (uploadWorkerId !== 'auto' ? uploadWorkerId : undefined) 
          : undefined,
      })
      return response.data
    },
    onSuccess: (data) => {
      toast({
        title: 'Mirror job started',
        description: `Job ID: ${data.job_id}`,
      })
      setSourceChannel('')
      setTargetChannel('')
      setLocalStoragePath('F:/Project/Moviestream/temp')
      setDownloadWorkerId('auto')
      setUploadWorkerId('auto')
      queryClient.invalidateQueries({ queryKey: ['recent-jobs'] })
      queryClient.invalidateQueries({ queryKey: ['mirror-jobs'] })
    },
    onError: (error: any) => {
      toast({
        title: 'Error',
        description: error.response?.data?.detail || 'Failed to start mirror job',
        variant: 'destructive',
      })
    },
  })

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    
    // Validation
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

  // Folder picker handler - open dialog
  const handleBrowseFolder = () => {
    setShowFolderPicker(true)
  }

  const handleFolderSelect = (path: string) => {
    setLocalStoragePath(path)
    toast({
      title: 'Folder selected',
      description: path,
    })
  }

  const needsTargetChannel = destinationType === 'telegram' || destinationType === 'both'
  const needsLocalPath = destinationType === 'local' || destinationType === 'both'
  const needsUploadWorker = destinationType === 'telegram' || destinationType === 'both'

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <Copy className="h-5 w-5" />
          Start Mirror Job
        </CardTitle>
        <CardDescription>
          Copy videos from one channel to another destination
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
              Channel username or ID to copy videos from
            </p>
          </div>

          {/* Destination Type */}
          <div className="space-y-3">
            <Label>Destination</Label>
            <RadioGroup
              value={destinationType}
              onValueChange={(value: string) => setDestinationType(value as DestinationType)}
              className="grid grid-cols-2 gap-4"
            >
              <Label
                htmlFor="dest-telegram"
                className={`flex flex-col items-center justify-between rounded-md border-2 p-4 cursor-pointer hover:bg-accent ${
                  destinationType === 'telegram' ? 'border-primary bg-primary/5' : 'border-muted'
                }`}
              >
                <RadioGroupItem value="telegram" id="dest-telegram" className="sr-only" />
                <Send className="h-6 w-6 mb-2" />
                <span className="text-sm font-medium">Telegram</span>
                <span className="text-xs text-muted-foreground text-center">Upload to channel</span>
              </Label>
              
              <Label
                htmlFor="dest-local"
                className={`flex flex-col items-center justify-between rounded-md border-2 p-4 cursor-pointer hover:bg-accent ${
                  destinationType === 'local' ? 'border-primary bg-primary/5' : 'border-muted'
                }`}
              >
                <RadioGroupItem value="local" id="dest-local" className="sr-only" />
                <HardDrive className="h-6 w-6 mb-2" />
                <span className="text-sm font-medium">Local Storage</span>
                <span className="text-xs text-muted-foreground text-center">Save to disk</span>
              </Label>
              
              <Label
                htmlFor="dest-both"
                className={`flex flex-col items-center justify-between rounded-md border-2 p-4 cursor-pointer hover:bg-accent ${
                  destinationType === 'both' ? 'border-primary bg-primary/5' : 'border-muted'
                }`}
              >
                <RadioGroupItem value="both" id="dest-both" className="sr-only" />
                <div className="flex gap-1 mb-2">
                  <Send className="h-5 w-5" />
                  <HardDrive className="h-5 w-5" />
                </div>
                <span className="text-sm font-medium">Both</span>
                <span className="text-xs text-muted-foreground text-center">Telegram + Local</span>
              </Label>
              
              <Label
                htmlFor="dest-download"
                className={`flex flex-col items-center justify-between rounded-md border-2 p-4 cursor-pointer hover:bg-accent ${
                  destinationType === 'download_only' ? 'border-primary bg-primary/5' : 'border-muted'
                }`}
              >
                <RadioGroupItem value="download_only" id="dest-download" className="sr-only" />
                <Download className="h-6 w-6 mb-2" />
                <span className="text-sm font-medium">Download Only</span>
                <span className="text-xs text-muted-foreground text-center">No processing</span>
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
              <p className="text-xs text-muted-foreground">
                Channel to upload videos to
              </p>
            </div>
          )}

          {/* Local Storage Path (conditional) */}
          {needsLocalPath && (
            <div className="space-y-2 p-4 border border-primary/30 bg-primary/5 rounded-lg">
              <Label htmlFor="local_path" className="text-primary">
                Local Storage Path <span className="text-destructive">*</span>
              </Label>
              <div className="flex gap-2">
                <Input
                  id="local_path"
                  placeholder="F:/Project/Moviestream/temp or C:\Videos\Mirror"
                  value={localStoragePath}
                  onChange={(e) => setLocalStoragePath(e.target.value)}
                  required={needsLocalPath}
                  className="border-primary/50 flex-1"
                />
                <Button 
                  type="button" 
                  variant="outline" 
                  onClick={handleBrowseFolder}
                  className="shrink-0"
                >
                  <FolderOpen className="h-4 w-4 mr-2" />
                  Browse
                </Button>
              </div>
              <div className="flex flex-wrap gap-2 mt-2">
                <span className="text-xs text-muted-foreground">Quick paths:</span>
                <Button
                  type="button"
                  variant="ghost"
                  size="sm"
                  className="h-6 text-xs px-2"
                  onClick={() => setLocalStoragePath('F:/Project/Moviestream/temp')}
                >
                  Project Temp
                </Button>
                <Button
                  type="button"
                  variant="ghost"
                  size="sm"
                  className="h-6 text-xs px-2"
                  onClick={() => setLocalStoragePath('C:/Users/Administrator/Downloads')}
                >
                  Downloads
                </Button>
                <Button
                  type="button"
                  variant="ghost"
                  size="sm"
                  className="h-6 text-xs px-2"
                  onClick={() => setLocalStoragePath('D:/Videos/Mirror')}
                >
                  D:/Videos
                </Button>
              </div>
              <p className="text-xs text-muted-foreground">
                📁 Folder path to save downloaded videos. Worker will create folder if it doesn't exist.
              </p>
            </div>
          )}

          {/* Advanced Options */}
          <Collapsible open={showAdvanced} onOpenChange={setShowAdvanced}>
            <CollapsibleTrigger asChild>
              <Button type="button" variant="ghost" className="w-full justify-between">
                <span className="flex items-center gap-2">
                  <Bot className="h-4 w-4" />
                  Worker Selection
                  {(downloadWorkerId !== 'auto' || uploadWorkerId !== 'auto') && (
                    <span className="text-xs bg-primary/20 text-primary px-2 py-0.5 rounded">
                      Custom
                    </span>
                  )}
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
                  No workers configured. <a href="/dashboard/settings" className="text-primary underline">Add workers</a> in Settings.
                </div>
              ) : (
                <>
                  <div className="space-y-2">
                    <Label htmlFor="download_worker">Download Worker</Label>
                    <Select value={downloadWorkerId} onValueChange={setDownloadWorkerId}>
                      <SelectTrigger>
                        <SelectValue placeholder="Auto-select best worker" />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="auto">Auto-select best worker</SelectItem>
                        {workers.map((worker) => (
                          <SelectItem key={worker.id} value={worker.id}>
                            <span className="flex items-center gap-2">
                              {worker.name}
                              {worker.status === 'connected' ? (
                                <span className="h-2 w-2 rounded-full bg-green-500" />
                              ) : (
                                <span className="h-2 w-2 rounded-full bg-muted-foreground" />
                              )}
                            </span>
                          </SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                    <p className="text-xs text-muted-foreground">
                      Worker to download from source channel
                    </p>
                  </div>

                  {needsUploadWorker && (
                    <div className="space-y-2">
                      <Label htmlFor="upload_worker">Upload Worker</Label>
                      <Select value={uploadWorkerId} onValueChange={setUploadWorkerId}>
                        <SelectTrigger>
                          <SelectValue placeholder="Auto-select best worker" />
                        </SelectTrigger>
                        <SelectContent>
                          <SelectItem value="auto">Auto-select best worker</SelectItem>
                          {workers.map((worker) => (
                            <SelectItem key={worker.id} value={worker.id}>
                              <span className="flex items-center gap-2">
                                {worker.name}
                                {worker.status === 'connected' ? (
                                  <span className="h-2 w-2 rounded-full bg-green-500" />
                                ) : (
                                  <span className="h-2 w-2 rounded-full bg-muted-foreground" />
                                )}
                              </span>
                            </SelectItem>
                          ))}
                        </SelectContent>
                      </Select>
                      <p className="text-xs text-muted-foreground">
                        Worker to upload to target channel (can be different from download worker)
                      </p>
                    </div>
                  )}

                  {connectedWorkers.length === 0 && (
                    <div className="text-xs text-amber-500 bg-amber-500/10 p-2 rounded">
                      No workers are currently connected. Jobs will queue until a worker connects.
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
                Starting...
              </>
            ) : (
              'Start Mirror'
            )}
          </Button>
        </form>
      </CardContent>

      {/* Folder Picker Dialog */}
      <FolderPicker
        open={showFolderPicker}
        onOpenChange={setShowFolderPicker}
        onSelect={handleFolderSelect}
        initialPath={localStoragePath || 'F:/Project/Moviestream/temp'}
      />
    </Card>
  )
}
