import { MonitoringDashboard } from '@/components/monitoring/monitoring-dashboard'

export default function MonitoringPage() {
  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <div className="flex items-center gap-2 text-muted-foreground text-sm mb-1">
          <span>Pages</span>
          <span>/</span>
          <span className="text-foreground">Monitoring</span>
        </div>
        <h1 className="text-3xl font-bold text-foreground">System Overview</h1>
        <p className="text-muted-foreground mt-1">
          Real-time insights into workers, queues, and system health.
        </p>
      </div>
      
      {/* Dashboard Content */}
      <MonitoringDashboard />
    </div>
  )
}
