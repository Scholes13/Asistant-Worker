'use client'

import { StatsOverview } from '@/components/dashboard/stats-overview'
import { RecentJobs } from '@/components/dashboard/recent-jobs'
import { QuickActions } from '@/components/dashboard/quick-actions'
import { ConnectionStatus } from '@/components/dashboard/connection-status'
import { WorkerActivityPanel } from '@/components/dashboard/worker-activity'
import { Activity, TrendingUp, Zap } from 'lucide-react'

export default function DashboardPage() {
  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4">
        <div>
          <div className="flex items-center gap-2 text-muted-foreground text-sm mb-1">
            <span>Pages</span>
            <span>/</span>
            <span className="text-foreground">Dashboard</span>
          </div>
          <h1 className="text-2xl lg:text-3xl font-bold text-foreground">Dashboard</h1>
        </div>
        <div className="flex items-center gap-3">
          <div className="flex items-center gap-2 px-3 py-1.5 rounded-lg bg-primary/10 border border-primary/20">
            <div className="w-2 h-2 rounded-full bg-primary animate-pulse"></div>
            <span className="text-sm text-primary">All Systems Operational</span>
          </div>
        </div>
      </div>

      {/* Stats Cards Row */}
      <StatsOverview />
      
      {/* Main Grid */}
      <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">
        {/* Left Column - 2/3 width */}
        <div className="xl:col-span-2 space-y-6">
          {/* Quick Actions */}
          <QuickActions />
          
          {/* Recent Jobs */}
          <RecentJobs />
        </div>
        
        {/* Right Column - 1/3 width */}
        <div className="space-y-6">
          {/* Connection Status */}
          <ConnectionStatus />
          
          {/* Worker Activity */}
          <WorkerActivityPanel />
          
          {/* Activity Feed */}
          <div className="rounded-xl bg-card border border-border p-6">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-lg font-semibold text-foreground flex items-center gap-2">
                <Activity className="h-5 w-5 text-primary" />
                Activity Feed
              </h3>
            </div>
            <div className="space-y-4">
              {[
                { action: 'Worker started', time: 'Just now', type: 'success' },
                { action: 'System connected', time: '2 min ago', type: 'info' },
                { action: 'Redis sync completed', time: '5 min ago', type: 'success' },
              ].map((item, i) => (
                <div key={i} className="flex items-start gap-3">
                  <div className={`w-2 h-2 rounded-full mt-2 ${
                    item.type === 'success' ? 'bg-primary' : 
                    item.type === 'info' ? 'bg-blue-500' : 'bg-yellow-500'
                  }`}></div>
                  <div className="flex-1">
                    <p className="text-sm text-foreground">{item.action}</p>
                    <p className="text-xs text-muted-foreground">{item.time}</p>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
