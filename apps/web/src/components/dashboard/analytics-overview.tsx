"use client"

import { useQuery } from '@tanstack/react-query'
import { statsApi } from '@/lib/api'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Download, Upload, Video, HardDrive } from 'lucide-react'

interface StatCardProps {
  title: string
  value: string | number
  subValue?: string
  icon: any
  description?: string
}

function StatCard({ title, value, subValue, icon: Icon, description }: StatCardProps) {
  return (
    <Card>
      <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
        <CardTitle className="text-sm font-medium">
          {title}
        </CardTitle>
        <Icon className="h-4 w-4 text-muted-foreground" />
      </CardHeader>
      <CardContent>
        <div className="text-2xl font-bold">{value}</div>
        {(subValue || description) && (
          <p className="text-xs text-muted-foreground">
            {subValue && <span className="text-green-500 font-medium mr-1">{subValue}</span>}
            {description}
          </p>
        )}
      </CardContent>
    </Card>
  )
}

export function AnalyticsOverview() {
  const { data, isLoading } = useQuery({
    queryKey: ['stats-overview'],
    queryFn: async () => {
      const response = await statsApi.getOverview()
      return response.data
    }
  })

  if (isLoading) {
    return <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
      {[1, 2, 3, 4].map(i => (
        <Card key={i} className="animate-pulse">
          <CardHeader className="h-16" />
          <CardContent className="h-20" />
        </Card>
      ))}
    </div>
  }

  const stats = data || {
    total_downloads: 0,
    total_uploads: 0,
    total_mirrors: 0,
    data_processed_gb: 0,
    this_month: { downloads: 0, uploads: 0, mirrors: 0 }
  }

  return (
    <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
      <StatCard
        title="Total Downloads"
        value={stats.total_downloads}
        subValue={`+${stats.this_month?.downloads || 0}`}
        description="this month"
        icon={Download}
      />
      <StatCard
        title="Total Uploads"
        value={stats.total_uploads}
        subValue={`+${stats.this_month?.uploads || 0}`}
        description="this month"
        icon={Upload}
      />
      <StatCard
        title="Active Mirrors"
        value={stats.total_mirrors}
        subValue={`+${stats.this_month?.mirrors || 0}`}
        description="this month"
        icon={Video}
      />
      <StatCard
        title="Data Processed"
        value={`${stats.data_processed_gb.toFixed(1)} GB`}
        description="Lifetime volume"
        icon={HardDrive}
      />
    </div>
  )
}
