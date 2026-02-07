'use client'

import { useQuery } from '@tanstack/react-query'
import { monitoringApi } from '@/lib/api'
import { 
  Activity, 
  Server, 
  Layers, 
  AlertTriangle, 
  RefreshCw,
  Clock,
  CheckCircle2,
  XCircle
} from 'lucide-react'
import { Button } from '@/components/ui/button'
import { WorkerGrid } from './worker-grid'
import { QueueStats } from './queue-stats'
import { DLQSummary } from './dlq-summary'
import { formatDistanceToNow } from 'date-fns'

export function MonitoringDashboard() {
  const { data, isLoading, refetch, isRefetching, error } = useQuery({
    queryKey: ['monitoring-dashboard'],
    queryFn: async () => {
      const res = await monitoringApi.getDashboard()
      return res.data
    },
    refetchInterval: 3000, // Auto-refresh every 3 seconds for real-time feel
    refetchIntervalInBackground: true, // Continue refresh even when tab is not active
    staleTime: 2000, // Data considered stale after 2 seconds
  })

  if (isLoading && !data) {
    return (
      <div className="flex items-center justify-center h-[50vh]">
        <div className="flex flex-col items-center gap-4 text-muted-foreground">
          <RefreshCw className="w-8 h-8 animate-spin" />
          <p>Loading monitoring data...</p>
        </div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="p-6 rounded-xl border border-destructive/20 bg-destructive/5 text-center">
        <AlertTriangle className="w-10 h-10 text-destructive mx-auto mb-4" />
        <h3 className="text-lg font-semibold text-destructive">Failed to load monitoring data</h3>
        <p className="text-muted-foreground mt-2 mb-6">
          {(error as any)?.response?.data?.detail || error.message || 'Unknown error occurred'}
        </p>
        <Button onClick={() => refetch()} variant="outline">
          Try Again
        </Button>
      </div>
    )
  }

  const statusColors: Record<string, string> = {
    healthy: 'text-green-500 bg-green-500/10',
    degraded: 'text-yellow-500 bg-yellow-500/10',
    critical: 'text-red-500 bg-red-500/10'
  }

  const systemStatus = data?.system_status || 'healthy'
  const systemStatusColor = statusColors[systemStatus] || statusColors.healthy

  return (
    <div className="space-y-8">
      {/* Header - Clean & Seamless */}
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <h1 className="text-2xl font-bold">Monitoring Dashboard</h1>
          {isRefetching && (
            <span className="flex items-center gap-2 text-xs text-muted-foreground">
              <RefreshCw className="w-3 h-3 animate-spin" />
              Updating...
            </span>
          )}
        </div>
        <div className="flex items-center gap-3">
          <Button 
            variant="ghost" 
            size="sm" 
            className="h-8 gap-2" 
            onClick={() => refetch()}
            disabled={isRefetching}
          >
            <RefreshCw className={`w-4 h-4 ${isRefetching ? 'animate-spin' : ''}`} />
            Refresh
          </Button>
        </div>
      </div>

      {/* Top Stats Bar */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="p-4 rounded-xl border bg-card flex items-center justify-between">
          <div className="space-y-1">
            <p className="text-xs text-muted-foreground">System Status</p>
            <div className={`inline-flex items-center px-2 py-1 rounded-full text-xs font-semibold capitalize ${systemStatusColor}`}>
              <div className="w-2 h-2 rounded-full bg-current mr-2 animate-pulse" />
              {data?.system_status}
            </div>
          </div>
          <Activity className="w-5 h-5 text-muted-foreground" />
        </div>

        <div className="p-4 rounded-xl border bg-card flex items-center justify-between">
          <div className="space-y-1">
            <p className="text-xs text-muted-foreground">Active Workers</p>
            <p className="text-2xl font-bold">
              {data?.workers.filter((w: any) => w.status === 'online' || w.status === 'busy').length}
              <span className="text-muted-foreground text-sm font-normal ml-1">/ {data?.workers.length}</span>
            </p>
          </div>
          <Server className="w-5 h-5 text-muted-foreground" />
        </div>

        <div className="p-4 rounded-xl border bg-card flex items-center justify-between">
          <div className="space-y-1">
            <p className="text-xs text-muted-foreground">Queued Tasks</p>
            <p className="text-2xl font-bold">{data?.total_pending}</p>
          </div>
          <Layers className="w-5 h-5 text-muted-foreground" />
        </div>

        <div className="p-4 rounded-xl border bg-card flex items-center justify-between">
          <div className="space-y-1">
            <p className="text-xs text-muted-foreground">Failed Tasks</p>
            <p className={`text-2xl font-bold ${data?.total_failed > 0 ? 'text-red-500' : ''}`}>
              {data?.total_failed}
            </p>
          </div>
          <AlertTriangle className={`w-5 h-5 ${data?.total_failed > 0 ? 'text-red-500' : 'text-muted-foreground'}`} />
        </div>
      </div>

      {/* Main Content Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Left Column - Workers & Queues */}
        <div className="lg:col-span-2 space-y-8">
          <section className="space-y-4">
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-semibold flex items-center gap-2">
                <Server className="w-5 h-5 text-primary" />
                Worker Nodes
              </h2>
              <Button 
                variant="ghost" 
                size="sm" 
                className="h-8 gap-2" 
                onClick={() => refetch()}
                disabled={isRefetching}
              >
                <RefreshCw className={`w-3.5 h-3.5 ${isRefetching ? 'animate-spin' : ''}`} />
                Refresh
              </Button>
            </div>
            <WorkerGrid workers={data?.workers || []} />
          </section>

          <section className="space-y-4">
            <h2 className="text-lg font-semibold flex items-center gap-2">
              <Layers className="w-5 h-5 text-primary" />
              Queue Metrics
            </h2>
            <QueueStats queues={data?.queue_metrics || []} />
          </section>
        </div>

        {/* Right Column - DLQ & Details */}
        <div className="space-y-8">
          <section className="space-y-4">
            <h2 className="text-lg font-semibold flex items-center gap-2">
              <AlertTriangle className="w-5 h-5 text-primary" />
              System Health
            </h2>
            <DLQSummary totalCount={data?.dlq_count || 0} />
          </section>
        </div>
      </div>
    </div>
  )
}
