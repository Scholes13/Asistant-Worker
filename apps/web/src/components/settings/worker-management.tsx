'use client'

import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { workerApi } from '@/lib/api'
import { TelegramWorker, WorkerStatus } from '@/types'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Switch } from '@/components/ui/switch'
import { useToast } from '@/hooks/use-toast'
import { AddWorkerWizard } from './add-worker-wizard'
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from '@/components/ui/dialog'
import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
  AlertDialogTrigger,
} from '@/components/ui/alert-dialog'
import {
  Plus,
  Wifi,
  WifiOff,
  Trash2,
  Edit2,
  Loader2,
  Bot,
  User,
  Activity,
  Download,
  Upload,
  AlertCircle,
  Sparkles,
} from 'lucide-react'

const getStatusBadge = (status: WorkerStatus) => {
  const variants: Record<WorkerStatus, { variant: 'default' | 'secondary' | 'destructive' | 'outline', label: string }> = {
    connected: { variant: 'default', label: 'Connected' },
    disconnected: { variant: 'secondary', label: 'Disconnected' },
    connecting: { variant: 'outline', label: 'Connecting...' },
    error: { variant: 'destructive', label: 'Error' },
    flood_wait: { variant: 'destructive', label: 'Flood Wait' },
  }
  const config = variants[status] || variants.disconnected
  return <Badge variant={config.variant}>{config.label}</Badge>
}

export function WorkerManagement() {
  const [isAddDialogOpen, setIsAddDialogOpen] = useState(false)
  const [editingWorker, setEditingWorker] = useState<TelegramWorker | null>(null)
  const [formData, setFormData] = useState({
    name: '',
    phone_number: '',
  })
  
  const { toast } = useToast()
  const queryClient = useQueryClient()

  // Check if ENV has Telegram credentials
  const { data: envCheck } = useQuery({
    queryKey: ['workers-env-check'],
    queryFn: async () => {
      const response = await workerApi.checkEnv()
      return response.data as {
        available: boolean
        has_session?: boolean
        has_bot_token?: boolean
        account_info?: { id: number; username: string; first_name: string; phone: string } | null
        message: string
      }
    },
    staleTime: 60 * 1000, // 1 minute
  })

  // Fetch workers
  const { data: workersData, isLoading, error } = useQuery({
    queryKey: ['workers'],
    queryFn: async () => {
      const response = await workerApi.list()
      // API returns {workers: [...], total: N}
      const data = response.data
      return (data?.workers || data || []) as TelegramWorker[]
    },
    staleTime: 30 * 1000, // 30 seconds
  })

  const workers = Array.isArray(workersData) ? workersData : []

  // Import from ENV mutation
  const importEnvMutation = useMutation({
    mutationFn: async (workerName: string) => {
      const response = await workerApi.importFromEnv(workerName)
      return response.data
    },
    onSuccess: () => {
      toast({ title: 'Worker imported', description: 'Telegram account from environment has been imported' })
      queryClient.invalidateQueries({ queryKey: ['workers'] })
      queryClient.invalidateQueries({ queryKey: ['workers-env-check'] })
    },
    onError: (error: any) => {
      toast({
        title: 'Import failed',
        description: error.response?.data?.detail || error.message,
        variant: 'destructive',
      })
    },
  })

  // Create worker mutation (not used anymore for new workers)
  const createMutation = useMutation({
    mutationFn: async (data: typeof formData) => {
      const response = await workerApi.create({
        name: data.name,
        phone_number: data.phone_number || undefined,
      })
      return response.data
    },
    onSuccess: () => {
      toast({ title: 'Worker added', description: 'New worker has been created successfully' })
      queryClient.invalidateQueries({ queryKey: ['workers'] })
      setIsAddDialogOpen(false)
      resetForm()
    },
    onError: (error: any) => {
      toast({
        title: 'Failed to add worker',
        description: error.response?.data?.detail || error.message,
        variant: 'destructive',
      })
    },
  })

  // Update worker mutation
  const updateMutation = useMutation({
    mutationFn: async ({ id, data }: { id: string; data: Partial<typeof formData> & { is_active?: boolean } }) => {
      const response = await workerApi.update(id, data)
      return response.data
    },
    onSuccess: () => {
      toast({ title: 'Worker updated', description: 'Worker has been updated successfully' })
      queryClient.invalidateQueries({ queryKey: ['workers'] })
      setEditingWorker(null)
      resetForm()
    },
    onError: (error: any) => {
      toast({
        title: 'Failed to update worker',
        description: error.response?.data?.detail || error.message,
        variant: 'destructive',
      })
    },
  })

  // Delete worker mutation
  const deleteMutation = useMutation({
    mutationFn: async (id: string) => {
      await workerApi.delete(id)
    },
    onSuccess: () => {
      toast({ title: 'Worker deleted', description: 'Worker has been removed' })
      queryClient.invalidateQueries({ queryKey: ['workers'] })
    },
    onError: (error: any) => {
      toast({
        title: 'Failed to delete worker',
        description: error.response?.data?.detail || error.message,
        variant: 'destructive',
      })
    },
  })

  // Connect/Disconnect mutations
  const connectMutation = useMutation({
    mutationFn: async (id: string) => {
      const response = await workerApi.connect(id)
      return response.data
    },
    onSuccess: () => {
      toast({ title: 'Worker connected', description: 'Worker is now online' })
      queryClient.invalidateQueries({ queryKey: ['workers'] })
    },
    onError: (error: any) => {
      toast({
        title: 'Failed to connect',
        description: error.response?.data?.detail || error.message,
        variant: 'destructive',
      })
    },
  })

  const disconnectMutation = useMutation({
    mutationFn: async (id: string) => {
      const response = await workerApi.disconnect(id)
      return response.data
    },
    onSuccess: () => {
      toast({ title: 'Worker disconnected', description: 'Worker is now offline' })
      queryClient.invalidateQueries({ queryKey: ['workers'] })
    },
    onError: (error: any) => {
      toast({
        title: 'Failed to disconnect',
        description: error.response?.data?.detail || error.message,
        variant: 'destructive',
      })
    },
  })

  const resetForm = () => {
    setFormData({ name: '', phone_number: '' })
  }

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    if (editingWorker) {
      updateMutation.mutate({ id: editingWorker.id, data: formData })
    }
  }

  const openEditDialog = (worker: TelegramWorker) => {
    setEditingWorker(worker)
    setFormData({
      name: worker.name,
      phone_number: worker.phone_number || '',
    })
  }

  if (isLoading) {
    return (
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Bot className="h-5 w-5" />
            Telegram Workers
          </CardTitle>
          <CardDescription>Manage multiple Telegram accounts for parallel operations</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="flex items-center justify-center py-8">
            <Loader2 className="h-6 w-6 animate-spin text-muted-foreground" />
          </div>
        </CardContent>
      </Card>
    )
  }

  if (error) {
    return (
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Bot className="h-5 w-5" />
            Telegram Workers
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="flex items-center gap-2 text-destructive">
            <AlertCircle className="h-4 w-4" />
            <span>Failed to load workers</span>
          </div>
        </CardContent>
      </Card>
    )
  }

  return (
    <Card>
      <CardHeader>
        <div className="flex items-center justify-between">
          <div>
            <CardTitle className="flex items-center gap-2">
              <Bot className="h-5 w-5" />
              Telegram Workers
            </CardTitle>
            <CardDescription>
              Manage multiple Telegram accounts for parallel operations
            </CardDescription>
          </div>
          <Button size="sm" onClick={() => setIsAddDialogOpen(true)}>
            <Sparkles className="h-4 w-4 mr-2" />
            Add Worker
          </Button>
          
          {/* Add Worker Wizard - Auto OTP */}
          <AddWorkerWizard
            open={isAddDialogOpen}
            onOpenChange={(open) => {
              setIsAddDialogOpen(open)
              if (!open) {
                // Invalidate workers on dialog close (in case worker was added)
                queryClient.invalidateQueries({ queryKey: ['workers'] })
              }
            }}
          />
          
          {/* Edit Worker Dialog - Manual Session Input */}
          {editingWorker && (
            <Dialog open={!!editingWorker} onOpenChange={(open) => {
              if (!open) {
                setEditingWorker(null)
                resetForm()
              }
            }}>
              <DialogContent>
                <DialogHeader>
                  <DialogTitle>Edit Worker</DialogTitle>
                  <DialogDescription>
                    Update worker details. Leave session/token empty to keep existing.
                  </DialogDescription>
                </DialogHeader>
                <form onSubmit={handleSubmit}>
                  <div className="space-y-4 py-4">
                    <div className="space-y-2">
                      <Label htmlFor="name">Worker Name</Label>
                      <Input
                        id="name"
                        placeholder="My Telegram Account"
                        value={formData.name}
                        onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                        required
                      />
                    </div>
                    <div className="space-y-2">
                      <Label htmlFor="phone_number">Phone Number (Optional)</Label>
                      <Input
                        id="phone_number"
                        placeholder="+1234567890"
                        value={formData.phone_number}
                        onChange={(e) => setFormData({ ...formData, phone_number: e.target.value })}
                      />
                    </div>
                  </div>
                  <DialogFooter>
                    <Button
                      type="button"
                      variant="outline"
                      onClick={() => {
                        setEditingWorker(null)
                        resetForm()
                      }}
                    >
                      Cancel
                    </Button>
                    <Button 
                      type="submit" 
                      disabled={updateMutation.isPending}
                    >
                      {updateMutation.isPending && (
                        <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                      )}
                      Save Changes
                    </Button>
                  </DialogFooter>
                </form>
              </DialogContent>
            </Dialog>
          )}
        </div>
      </CardHeader>
      <CardContent>
        {/* Import from ENV banner */}
        {envCheck?.available && workers.length === 0 && (
          <div className="mb-6 p-4 border border-primary/30 bg-primary/5 rounded-lg">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                <div className="p-2 rounded-full bg-primary/10 text-primary">
                  <Wifi className="h-5 w-5" />
                </div>
                <div>
                  <p className="font-medium text-foreground">
                    Telegram Connection Detected
                  </p>
                  <p className="text-sm text-muted-foreground">
                    {envCheck.account_info 
                      ? `Account: ${envCheck.account_info.first_name}${envCheck.account_info.username ? ` (@${envCheck.account_info.username})` : ''}`
                      : 'Session found in environment variables'}
                  </p>
                </div>
              </div>
              <Button 
                onClick={() => importEnvMutation.mutate(envCheck.account_info?.first_name || 'Default Worker')}
                disabled={importEnvMutation.isPending}
              >
                {importEnvMutation.isPending ? (
                  <>
                    <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                    Importing...
                  </>
                ) : (
                  <>
                    <Download className="h-4 w-4 mr-2" />
                    Import Worker
                  </>
                )}
              </Button>
            </div>
          </div>
        )}

        {workers.length === 0 ? (
          <div className="text-center py-8 text-muted-foreground">
            <Bot className="h-12 w-12 mx-auto mb-4 opacity-50" />
            <p>No workers configured yet</p>
            <p className="text-sm">
              {envCheck?.available 
                ? 'Click "Import Worker" above to add your connected account'
                : 'Add a Telegram account or bot to get started'}
            </p>
          </div>
        ) : (
          <div className="space-y-4">
            {workers.map((worker) => (
              <div
                key={worker.id}
                className="flex items-center justify-between p-4 border rounded-lg bg-card"
              >
                <div className="flex items-center gap-4">
                  <div className={`p-2 rounded-full ${
                    worker.status === 'connected' 
                      ? 'bg-primary/10 text-primary' 
                      : 'bg-muted text-muted-foreground'
                  }`}>
                    {worker.bot_token ? (
                      <Bot className="h-5 w-5" />
                    ) : (
                      <User className="h-5 w-5" />
                    )}
                  </div>
                  <div>
                    <div className="flex items-center gap-2">
                      <span className="font-medium">{worker.name}</span>
                      {getStatusBadge(worker.status)}
                    </div>
                    <div className="flex items-center gap-4 mt-1 text-sm text-muted-foreground">
                      {worker.phone_number && (
                        <span>{worker.phone_number}</span>
                      )}
                      <span className="flex items-center gap-1">
                        <Download className="h-3 w-3" />
                        {worker.total_downloads}
                      </span>
                      <span className="flex items-center gap-1">
                        <Upload className="h-3 w-3" />
                        {worker.total_uploads}
                      </span>
                      {worker.total_errors > 0 && (
                        <span className="flex items-center gap-1 text-destructive">
                          <AlertCircle className="h-3 w-3" />
                          {worker.total_errors}
                        </span>
                      )}
                    </div>
                  </div>
                </div>
                <div className="flex items-center gap-2">
                  <div className="flex items-center gap-2 mr-4">
                    <Label htmlFor={`active-${worker.id}`} className="text-sm text-muted-foreground">
                      Active
                    </Label>
                    <Switch
                      id={`active-${worker.id}`}
                      checked={worker.is_active}
                      onCheckedChange={(checked: boolean) => {
                        updateMutation.mutate({ id: worker.id, data: { is_active: checked } })
                      }}
                    />
                  </div>
                  {worker.status === 'connected' ? (
                    <Button
                      size="sm"
                      variant="outline"
                      onClick={() => disconnectMutation.mutate(worker.id)}
                      disabled={disconnectMutation.isPending}
                    >
                      <WifiOff className="h-4 w-4 mr-1" />
                      Disconnect
                    </Button>
                  ) : (
                    <Button
                      size="sm"
                      variant="outline"
                      onClick={() => connectMutation.mutate(worker.id)}
                      disabled={connectMutation.isPending || !worker.is_active}
                    >
                      <Wifi className="h-4 w-4 mr-1" />
                      Connect
                    </Button>
                  )}
                  <Button
                    size="sm"
                    variant="ghost"
                    onClick={() => openEditDialog(worker)}
                  >
                    <Edit2 className="h-4 w-4" />
                  </Button>
                  <AlertDialog>
                    <AlertDialogTrigger asChild>
                      <Button size="sm" variant="ghost" className="text-destructive hover:text-destructive">
                        <Trash2 className="h-4 w-4" />
                      </Button>
                    </AlertDialogTrigger>
                    <AlertDialogContent>
                      <AlertDialogHeader>
                        <AlertDialogTitle>Delete Worker</AlertDialogTitle>
                        <AlertDialogDescription>
                          Are you sure you want to delete "{worker.name}"? This action cannot be undone.
                        </AlertDialogDescription>
                      </AlertDialogHeader>
                      <AlertDialogFooter>
                        <AlertDialogCancel>Cancel</AlertDialogCancel>
                        <AlertDialogAction
                          className="bg-destructive text-destructive-foreground hover:bg-destructive/90"
                          onClick={() => deleteMutation.mutate(worker.id)}
                        >
                          Delete
                        </AlertDialogAction>
                      </AlertDialogFooter>
                    </AlertDialogContent>
                  </AlertDialog>
                </div>
              </div>
            ))}
          </div>
        )}
      </CardContent>
    </Card>
  )
}
