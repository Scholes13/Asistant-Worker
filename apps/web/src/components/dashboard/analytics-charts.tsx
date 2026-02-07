"use client"

import { useQuery } from '@tanstack/react-query'
import { statsApi } from '@/lib/api'
import { Bar, BarChart, ResponsiveContainer, XAxis, YAxis, Tooltip, Legend } from 'recharts'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { format, subDays } from 'date-fns'

export function AnalyticsCharts() {
  const { data: dailyStats, isLoading } = useQuery({
    queryKey: ['stats-daily'],
    queryFn: async () => {
      const response = await statsApi.getDaily({
        from_date: format(subDays(new Date(), 30), 'yyyy-MM-dd'),
        to_date: format(new Date(), 'yyyy-MM-dd')
      })
      return response.data
    }
  })

  if (isLoading) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>Activity (Last 30 Days)</CardTitle>
          <CardDescription>Daily downloads and uploads</CardDescription>
        </CardHeader>
        <CardContent className="h-[350px] flex items-center justify-center">
          <p className="text-muted-foreground">Loading charts...</p>
        </CardContent>
      </Card>
    )
  }

  const data = dailyStats?.data || []

  return (
    <Card className="col-span-4">
      <CardHeader>
        <CardTitle>Activity (Last 30 Days)</CardTitle>
        <CardDescription>
          Daily downloads and uploads
        </CardDescription>
      </CardHeader>
      <CardContent className="pl-2">
        <div className="h-[350px] w-full">
          {data.length > 0 ? (
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data}>
                <XAxis 
                  dataKey="date" 
                  stroke="#888888" 
                  fontSize={12} 
                  tickLine={false} 
                  axisLine={false}
                  tickFormatter={(value: any) => format(new Date(value), 'MMM dd')}
                />
                <YAxis
                  stroke="#888888"
                  fontSize={12}
                  tickLine={false}
                  axisLine={false}
                  tickFormatter={(value: any) => `${value}`}
                />
                <Tooltip 
                  contentStyle={{ backgroundColor: 'hsl(var(--card))', borderRadius: 'var(--radius)', border: '1px solid hsl(var(--border))' }}
                  labelStyle={{ color: 'hsl(var(--foreground))' }}
                  labelFormatter={(value: any) => format(new Date(value), 'PPP')}
                />
                <Legend />
                <Bar 
                  name="Downloads" 
                  dataKey="downloads" 
                  fill="hsl(var(--primary))" 
                  radius={[4, 4, 0, 0]} 
                />
                <Bar 
                  name="Uploads" 
                  dataKey="uploads" 
                  fill="#82ca9d" 
                  radius={[4, 4, 0, 0]} 
                />
              </BarChart>
            </ResponsiveContainer>
          ) : (
             <div className="h-full flex items-center justify-center text-muted-foreground">
               No data available for this period
             </div>
          )}
        </div>
      </CardContent>
    </Card>
  )
}
