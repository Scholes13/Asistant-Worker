'use client'

import { useQuery } from '@tanstack/react-query'
import { Badge } from '@/components/ui/badge'
import { Server, Database, RefreshCw, CheckCircle2, Zap } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { useAuth } from '@/hooks/use-auth'

interface TelegramAccount {
  id: number
  username: string | null
  first_name: string
  last_name: string | null
  phone: string | null
  photo_url: string | null
}

interface WorkerStatus {
  is_running: boolean
  uptime_seconds: number | null
  current_job: string | null
  jobs_in_queue: number
}

interface ConnectionStatusData {
  telegram_connected: boolean
  telegram_account: TelegramAccount | null
  worker_status: WorkerStatus
  redis_connected: boolean
  supabase_connected: boolean
}

export function ConnectionStatus() {
  const { session } = useAuth()

  const { data: status, error, refetch, isFetching } = useQuery<ConnectionStatusData>({
    queryKey: ['connection-status'],
    queryFn: async () => {
      if (!session?.access_token) {
        throw new Error('No session')
      }
      const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/api/v1/connection/status`, {
        headers: {
          'Authorization': `Bearer ${session.access_token}`
        }
      })
      
      if (!response.ok) {
        throw new Error('Failed to fetch status')
      }
      return response.json()
    },
    enabled: !!session?.access_token,
    staleTime: 2 * 60 * 1000, // Data dianggap fresh selama 2 menit
    refetchInterval: 30000, // Auto refresh setiap 30 detik (background)
  })

  const services = [
    {
      name: 'Database',
      connected: status?.supabase_connected,
      icon: Database,
    },
    {
      name: 'Redis',
      connected: status?.redis_connected,
      icon: Server,
    },
    {
      name: 'Worker',
      connected: status?.worker_status?.is_running,
      icon: Zap,
    },
  ]

  return (
    <div className="rounded-xl bg-card border border-border p-6 shadow-sm">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h3 className="text-lg font-semibold text-foreground flex items-center gap-2">
            <Server className="h-5 w-5 text-primary" />
            System Status
          </h3>
          <p className="text-sm text-muted-foreground">Connected services</p>
        </div>
        <Button 
          variant="ghost" 
          size="icon" 
          onClick={() => refetch()} 
          disabled={isFetching}
          className="text-muted-foreground hover:text-foreground h-8 w-8"
        >
          <RefreshCw className={`h-4 w-4 ${isFetching ? 'animate-spin' : ''}`} />
        </Button>
      </div>
      
      {/* Telegram Account */}
      <div className="mb-6 p-4 rounded-xl bg-secondary/30 border border-border">
        <div className="flex items-center gap-4">
          <div className="relative">
            <div className="w-12 h-12 rounded-full bg-primary/20 border border-primary/20 flex items-center justify-center text-primary font-bold text-lg">
              {status?.telegram_account?.first_name?.[0] || 'T'}
            </div>
            {status?.telegram_connected && (
              <div className="absolute -bottom-1 -right-1 w-4 h-4 bg-primary rounded-full border-2 border-background flex items-center justify-center">
                <CheckCircle2 className="h-2.5 w-2.5 text-primary-foreground" />
              </div>
            )}
          </div>
          <div className="flex-1">
            <div className="flex items-center gap-2">
              <p className="font-semibold text-foreground">
                {status?.telegram_account?.first_name || 'Telegram'} {status?.telegram_account?.last_name || ''}
              </p>
              {status?.telegram_connected ? (
                <Badge className="bg-primary/20 text-primary border-primary/30 text-[10px] hover:bg-primary/20">Connected</Badge>
              ) : (
                <Badge className="bg-destructive/20 text-destructive border-destructive/30 text-[10px] hover:bg-destructive/20">Disconnected</Badge>
              )}
            </div>
            <p className="text-sm text-muted-foreground">
              {status?.telegram_account?.username ? `@${status.telegram_account.username}` : 'No username'}
              {status?.telegram_account?.id && ` • ID: ${status.telegram_account.id}`}
            </p>
          </div>
        </div>
      </div>

      {/* Service Status Grid */}
      <div className="space-y-3">
        {services.map((service) => (
          <div 
            key={service.name}
            className="flex items-center justify-between p-3 rounded-xl bg-secondary/20 border border-border"
          >
            <div className="flex items-center gap-3">
              <div className={`p-2 rounded-lg ${service.connected ? 'bg-primary/10' : 'bg-destructive/10'}`}>
                <service.icon className={`h-4 w-4 ${service.connected ? 'text-primary' : 'text-destructive'}`} />
              </div>
              <span className="text-sm text-foreground">{service.name}</span>
            </div>
            <div className="flex items-center gap-2">
              {service.connected ? (
                <>
                  <span className="text-xs text-primary">Online</span>
                  <div className="w-2 h-2 rounded-full bg-primary animate-pulse"></div>
                </>
              ) : (
                <>
                  <span className="text-xs text-destructive">Offline</span>
                  <div className="w-2 h-2 rounded-full bg-destructive"></div>
                </>
              )}
            </div>
          </div>
        ))}
      </div>

      {/* Queue Status */}
      {status?.worker_status && (
        <div className="mt-4 p-3 rounded-xl bg-secondary/20 border border-border">
          <div className="flex items-center justify-between">
            <span className="text-sm text-muted-foreground">Jobs in Queue</span>
            <span className="text-lg font-bold text-foreground">{status.worker_status.jobs_in_queue}</span>
          </div>
        </div>
      )}

      {error && (
        <div className="mt-4 p-3 rounded-xl bg-destructive/10 border border-destructive/20 text-center">
          <p className="text-sm text-destructive">Connection error</p>
        </div>
      )}
    </div>
  )
}
