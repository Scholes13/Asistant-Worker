'use client'

import { useQuery } from '@tanstack/react-query'
import { statsApi } from '@/lib/api'
import { Download, Upload, Copy, HardDrive, TrendingUp, TrendingDown } from 'lucide-react'
import { formatNumber } from '@/lib/utils'

export function StatsOverview() {
  const { data: stats, isLoading } = useQuery({
    queryKey: ['stats-overview'],
    queryFn: async () => {
      const response = await statsApi.overview()
      return response.data
    },
  })

  const cards = [
    {
      title: "Today's Downloads",
      value: stats?.total_downloads || 0,
      change: '+12%',
      trend: 'up',
      icon: Download,
      color: 'text-primary',
      bg: 'bg-primary/10',
    },
    {
      title: "Today's Uploads",
      value: stats?.total_uploads || 0,
      change: '+8%',
      trend: 'up',
      icon: Upload,
      color: 'text-primary',
      bg: 'bg-primary/10',
    },
    {
      title: 'Videos Mirrored',
      value: stats?.total_mirrors || 0,
      change: '-3%',
      trend: 'down',
      icon: Copy,
      color: 'text-primary',
      bg: 'bg-primary/10',
    },
    {
      title: 'Data Processed',
      value: `${stats?.data_processed_gb?.toFixed(1) || '0.0'} GB`,
      change: '+24%',
      trend: 'up',
      icon: HardDrive,
      color: 'text-primary',
      bg: 'bg-primary/10',
      isText: true,
    },
  ]

  return (
    <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
      {cards.map((card) => (
        <div 
          key={card.title} 
          className="relative overflow-hidden rounded-xl bg-card border border-border p-6 hover:border-primary/50 transition-all duration-300 group shadow-sm"
        >
          {/* Glow effect - Subtle Green */}
          <div className="absolute -top-12 -right-12 w-32 h-32 bg-primary/5 rounded-full blur-3xl opacity-50 group-hover:opacity-100 transition-opacity"></div>
          
          <div className="relative">
            <div className="flex items-center justify-between mb-4">
              <div className={`p-2.5 rounded-lg ${card.bg} border border-primary/10`}>
                <card.icon className={`h-5 w-5 ${card.color}`} />
              </div>
              <div className={`flex items-center gap-1 text-xs font-medium px-2 py-1 rounded-full ${
                card.trend === 'up' 
                  ? 'text-primary bg-primary/10' 
                  : 'text-destructive bg-destructive/10'
              }`}>
                {card.trend === 'up' ? <TrendingUp className="h-3 w-3" /> : <TrendingDown className="h-3 w-3" />}
                {card.change}
              </div>
            </div>
            
            <div className="space-y-1">
              <p className="text-3xl font-bold text-foreground">
                {isLoading ? (
                  <span className="inline-block w-16 h-8 bg-secondary rounded animate-pulse"></span>
                ) : (
                  card.isText ? card.value : formatNumber(Number(card.value))
                )}
              </p>
              <p className="text-sm text-muted-foreground">{card.title}</p>
            </div>
          </div>
        </div>
      ))}
    </div>
  )
}
