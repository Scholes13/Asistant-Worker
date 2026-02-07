'use client'

import { useQuery } from '@tanstack/react-query'
import { dlqApi } from '@/lib/api'
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { 
  AlertOctagon, 
  ArrowRight, 
  RefreshCw, 
  Trash2,
  AlertCircle
} from 'lucide-react'
import { formatDuration } from '@/lib/utils'
import { formatDistanceToNow } from 'date-fns'

export function DLQSummary({ totalCount }: { totalCount: number }) {
  const { data: recentErrors, isLoading } = useQuery({
    queryKey: ['dlq-recent'],
    queryFn: async () => {
      const res = await dlqApi.entries({ limit: 5, status: 'failed' })
      return res.data
    },
    // Only fetch if we have errors
    enabled: totalCount > 0
  })

  if (totalCount === 0) {
    return (
      <Card className="bg-green-500/5 border-green-500/20">
        <CardContent className="flex items-center justify-between p-6">
          <div className="flex items-center gap-4">
            <div className="p-3 bg-green-500/10 rounded-full">
              <CheckCircle2 className="w-6 h-6 text-green-500" />
            </div>
            <div>
              <h3 className="font-semibold text-lg">No Failed Tasks</h3>
              <p className="text-muted-foreground text-sm">All systems functioning normally</p>
            </div>
          </div>
        </CardContent>
      </Card>
    )
  }

  // Need CheckCircle2 for the above return
  // But wait, CheckCircle2 is not imported. 
  // Let me fix imports.

  return (
    <Card className="border-red-500/20 shadow-sm">
      <CardHeader className="flex flex-row items-center justify-between pb-2">
        <div>
          <CardTitle className="flex items-center gap-2 text-red-500">
            <AlertOctagon className="w-5 h-5" />
            Dead Letter Queue
          </CardTitle>
          <CardDescription>
            {totalCount} failed tasks requiring attention
          </CardDescription>
        </div>
        <Button variant="outline" size="sm" className="gap-2" asChild>
          <a href="/dashboard/dlq">
            Manage DLQ <ArrowRight className="w-4 h-4" />
          </a>
        </Button>
      </CardHeader>
      <CardContent>
        {isLoading ? (
          <div className="space-y-2">
            {[1, 2, 3].map(i => (
              <div key={i} className="h-12 bg-secondary/30 rounded-lg animate-pulse" />
            ))}
          </div>
        ) : (
          <div className="space-y-3">
            {(recentErrors?.items || []).map((error: any) => (
              <div 
                key={error.id} 
                className="flex items-start justify-between p-3 rounded-lg bg-secondary/20 hover:bg-secondary/30 transition-colors text-sm"
              >
                <div className="space-y-1">
                  <div className="flex items-center gap-2">
                    <span className="font-medium text-red-500">{error.error_type}</span>
                    <Badge variant="outline" className="text-[10px] h-5">
                      {error.task_name}
                    </Badge>
                  </div>
                  <p className="text-muted-foreground text-xs line-clamp-1">
                    {error.error_message}
                  </p>
                </div>
                <div className="text-xs text-muted-foreground whitespace-nowrap ml-4">
                  {formatDistanceToNow(new Date(error.created_at), { addSuffix: true })}
                </div>
              </div>
            ))}
            
            {recentErrors?.items?.length === 0 && (
               <div className="text-center py-4 text-muted-foreground text-sm">
                 No recent errors found
               </div>
            )}
          </div>
        )}
      </CardContent>
    </Card>
  )
}

import { CheckCircle2 } from 'lucide-react'
