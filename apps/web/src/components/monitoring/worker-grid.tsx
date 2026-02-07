'use client'

import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Progress } from '@/components/ui/progress'
import { 
  Cpu, 
  HardDrive, 
  Wifi, 
  Activity, 
  Server, 
  AlertTriangle,
  Clock,
  CheckCircle2
} from 'lucide-react'

interface WorkerHealth {
  worker_id: string
  worker_name?: string
  status: 'online' | 'offline' | 'busy' | 'error'
  cpu_percent?: number
  memory_percent?: number
  disk_percent?: number
  active_tasks: number
  completed_tasks: number
  failed_tasks: number
  uptime_seconds?: number
  last_heartbeat?: string
}

interface WorkerGridProps {
  workers: WorkerHealth[]
}

function StatusBadge({ status }: { status: string }) {
  const variants = {
    online: 'bg-green-500/15 text-green-500 hover:bg-green-500/25 border-green-500/20',
    busy: 'bg-blue-500/15 text-blue-500 hover:bg-blue-500/25 border-blue-500/20',
    offline: 'bg-zinc-500/15 text-zinc-500 hover:bg-zinc-500/25 border-zinc-500/20',
    error: 'bg-red-500/15 text-red-500 hover:bg-red-500/25 border-red-500/20',
  }

  const icons = {
    online: <CheckCircle2 className="w-3 h-3 mr-1" />,
    busy: <Activity className="w-3 h-3 mr-1 animate-pulse" />,
    offline: <Clock className="w-3 h-3 mr-1" />,
    error: <AlertTriangle className="w-3 h-3 mr-1" />,
  }

  return (
    <div className={`flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium border ${variants[status as keyof typeof variants] || variants.offline}`}>
      {icons[status as keyof typeof icons]}
      <span className="capitalize">{status}</span>
    </div>
  )
}

function MetricBar({ 
  icon: Icon, 
  label, 
  value, 
  colorClass = "bg-primary" 
}: { 
  icon: any, 
  label: string, 
  value?: number, 
  colorClass?: string 
}) {
  const safeValue = Math.min(Math.max(value || 0, 0), 100)
  
  return (
    <div className="space-y-1.5">
      <div className="flex justify-between text-xs text-muted-foreground">
        <div className="flex items-center gap-1.5">
          <Icon className="w-3.5 h-3.5" />
          <span>{label}</span>
        </div>
        <span>{safeValue.toFixed(1)}%</span>
      </div>
      <div className="h-1.5 w-full bg-secondary/50 rounded-full overflow-hidden">
        <div 
          className={`h-full rounded-full transition-all duration-500 ${colorClass}`} 
          style={{ width: `${safeValue}%` }}
        />
      </div>
    </div>
  )
}

function StatItem({ label, value }: { label: string, value: number | string }) {
  return (
    <div className="flex flex-col items-center p-2 rounded-lg bg-secondary/30">
      <span className="text-xl font-bold">{value}</span>
      <span className="text-[10px] uppercase tracking-wider text-muted-foreground">{label}</span>
    </div>
  )
}

function formatUptime(seconds?: number) {
  if (!seconds) return '-'
  const h = Math.floor(seconds / 3600)
  const m = Math.floor((seconds % 3600) / 60)
  return `${h}h ${m}m`
}

export function WorkerGrid({ workers }: WorkerGridProps) {
  if (workers.length === 0) {
    return (
      <div className="text-center py-12 border rounded-xl bg-card/50 border-dashed">
        <Server className="w-10 h-10 text-muted-foreground mx-auto mb-4 opacity-50" />
        <h3 className="text-lg font-medium">No Workers Connected</h3>
        <p className="text-muted-foreground text-sm mt-1">
          Start a worker instance to see it appear here.
        </p>
      </div>
    )
  }

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
      {workers.map((worker) => (
        <Card key={worker.worker_id} className="overflow-hidden hover:border-primary/50 transition-colors">
          <CardHeader className="pb-3 border-b bg-secondary/10">
            <div className="flex items-start justify-between">
              <div>
                <CardTitle className="text-base font-semibold flex items-center gap-2">
                  <Server className="w-4 h-4 text-primary" />
                  {worker.worker_name || 'Unknown Worker'}
                </CardTitle>
                <p className="text-xs text-muted-foreground mt-1 font-mono">
                  ID: {worker.worker_id.substring(0, 8)}...
                </p>
              </div>
              <StatusBadge status={worker.status} />
            </div>
          </CardHeader>
          
          <CardContent className="pt-4 space-y-6">
            {/* System Metrics */}
            <div className="space-y-3">
              <MetricBar 
                icon={Cpu} 
                label="CPU Usage" 
                value={worker.cpu_percent} 
                colorClass={worker.cpu_percent && worker.cpu_percent > 80 ? "bg-red-500" : "bg-blue-500"}
              />
              <MetricBar 
                icon={Activity} 
                label="RAM Usage" 
                value={worker.memory_percent} 
                colorClass={worker.memory_percent && worker.memory_percent > 80 ? "bg-red-500" : "bg-purple-500"}
              />
              <MetricBar 
                icon={HardDrive} 
                label="Disk Usage" 
                value={worker.disk_percent} 
                colorClass={worker.disk_percent && worker.disk_percent > 90 ? "bg-red-500" : "bg-orange-500"}
              />
            </div>

            {/* Task Stats */}
            <div className="grid grid-cols-3 gap-2">
              <StatItem label="Active" value={worker.active_tasks} />
              <StatItem label="Done" value={worker.completed_tasks} />
              <StatItem label="Failed" value={worker.failed_tasks} />
            </div>

            {/* Footer Info */}
            <div className="flex items-center justify-between text-xs text-muted-foreground pt-2 border-t">
              <div className="flex items-center gap-1.5">
                <Clock className="w-3.5 h-3.5" />
                <span>Uptime: {formatUptime(worker.uptime_seconds)}</span>
              </div>
              <div className="flex items-center gap-1.5">
                <Wifi className="w-3.5 h-3.5" />
                <span>v1.0.0</span>
              </div>
            </div>
          </CardContent>
        </Card>
      ))}
    </div>
  )
}
