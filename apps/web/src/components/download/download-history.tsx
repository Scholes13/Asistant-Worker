'use client'

import { useQuery } from '@tanstack/react-query'
import { downloadApi } from '@/lib/api'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { cn, formatFileSize } from '@/lib/utils'

const statusColors: Record<string, string> = {
  queued: 'bg-yellow-500',
  downloading: 'bg-blue-500',
  uploading: 'bg-purple-500',
  completed: 'bg-green-500',
  failed: 'bg-red-500',
}

const platformIcons: Record<string, string> = {
  youtube: '📺',
  tiktok: '🎵',
  instagram: '📷',
  twitter: '🐦',
  facebook: '📘',
  other: '🎬',
}

export function DownloadHistory() {
  const { data, isLoading } = useQuery({
    queryKey: ['download-history'],
    queryFn: async () => {
      const response = await downloadApi.history()
      return response.data
    },
    refetchInterval: 5000,
  })

  if (isLoading) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>Download History</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="text-center py-4 text-muted-foreground">Loading...</div>
        </CardContent>
      </Card>
    )
  }

  if (!data?.downloads?.length) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>Download History</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="text-center py-4 text-muted-foreground">
            No downloads yet
          </div>
        </CardContent>
      </Card>
    )
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>Download History</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="space-y-3">
          {data.downloads.map((dl: any) => (
            <div key={dl.id} className="flex items-center gap-3 p-3 border rounded-lg">
              <span className="text-2xl">
                {platformIcons[dl.platform] || platformIcons.other}
              </span>
              <div className="flex-1 min-w-0">
                <p className="font-medium truncate">
                  {dl.title || dl.url}
                </p>
                <div className="flex items-center gap-2 text-xs text-muted-foreground">
                  <div className={cn("w-2 h-2 rounded-full", statusColors[dl.status])} />
                  <span className="capitalize">{dl.status}</span>
                  {dl.file_size && (
                    <>
                      <span>•</span>
                      <span>{formatFileSize(dl.file_size)}</span>
                    </>
                  )}
                </div>
              </div>
            </div>
          ))}
        </div>
      </CardContent>
    </Card>
  )
}
