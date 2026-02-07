'use client'

import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { syncApi } from '@/lib/api'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { cn } from '@/lib/utils'
import { Pause, Play, Trash2 } from 'lucide-react'

export function SyncRulesList() {
  const queryClient = useQueryClient()

  const { data, isLoading } = useQuery({
    queryKey: ['sync-rules'],
    queryFn: async () => {
      const response = await syncApi.list()
      return response.data
    },
  })

  const pauseMutation = useMutation({
    mutationFn: (ruleId: string) => syncApi.pause(ruleId),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['sync-rules'] }),
  })

  const resumeMutation = useMutation({
    mutationFn: (ruleId: string) => syncApi.resume(ruleId),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['sync-rules'] }),
  })

  const deleteMutation = useMutation({
    mutationFn: (ruleId: string) => syncApi.delete(ruleId),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['sync-rules'] }),
  })

  if (isLoading) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>Sync Rules</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="text-center py-4 text-muted-foreground">Loading...</div>
        </CardContent>
      </Card>
    )
  }

  if (!data?.rules?.length) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>Sync Rules</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="text-center py-4 text-muted-foreground">
            No sync rules yet
          </div>
        </CardContent>
      </Card>
    )
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>Sync Rules</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="space-y-3">
          {data.rules.map((rule: any) => (
            <div key={rule.id} className="flex items-center gap-3 p-3 border rounded-lg">
              <div className={cn(
                "w-2 h-2 rounded-full",
                rule.is_paused ? "bg-orange-500" : "bg-green-500"
              )} />
              <div className="flex-1 min-w-0">
                <p className="font-medium truncate">
                  {rule.source_channel_name || rule.source_channel} → {rule.target_channel_name || rule.target_channel}
                </p>
                <p className="text-xs text-muted-foreground">
                  {rule.total_synced || 0} videos synced
                </p>
              </div>
              <div className="flex gap-1">
                {rule.is_paused ? (
                  <Button
                    size="icon"
                    variant="ghost"
                    onClick={() => resumeMutation.mutate(rule.id)}
                  >
                    <Play className="h-4 w-4" />
                  </Button>
                ) : (
                  <Button
                    size="icon"
                    variant="ghost"
                    onClick={() => pauseMutation.mutate(rule.id)}
                  >
                    <Pause className="h-4 w-4" />
                  </Button>
                )}
                <Button
                  size="icon"
                  variant="ghost"
                  onClick={() => deleteMutation.mutate(rule.id)}
                >
                  <Trash2 className="h-4 w-4" />
                </Button>
              </div>
            </div>
          ))}
        </div>
      </CardContent>
    </Card>
  )
}
