'use client'

import { useState } from 'react'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import { downloadApi } from '@/lib/api'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { useToast } from '@/hooks/use-toast'

export function DownloadForm() {
  const [url, setUrl] = useState('')
  const [targetChannel, setTargetChannel] = useState('')
  const { toast } = useToast()
  const queryClient = useQueryClient()

  const mutation = useMutation({
    mutationFn: async () => {
      const response = await downloadApi.fromUrl({
        url,
        target_channel: targetChannel || undefined,
      })
      return response.data
    },
    onSuccess: (data) => {
      toast({
        title: 'Download started',
        description: `Platform: ${data.platform}`,
      })
      setUrl('')
      queryClient.invalidateQueries({ queryKey: ['download-history'] })
    },
    onError: (error: any) => {
      toast({
        title: 'Error',
        description: error.response?.data?.detail || 'Failed to start download',
        variant: 'destructive',
      })
    },
  })

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    if (!url) return
    mutation.mutate()
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>Download Video</CardTitle>
        <CardDescription>
          Download from YouTube, TikTok, Instagram, Twitter, etc.
        </CardDescription>
      </CardHeader>
      <CardContent>
        <form onSubmit={handleSubmit} className="space-y-4">
          <div className="space-y-2">
            <Label htmlFor="url">Video URL</Label>
            <Input
              id="url"
              placeholder="https://youtube.com/watch?v=..."
              value={url}
              onChange={(e) => setUrl(e.target.value)}
              required
            />
          </div>

          <div className="space-y-2">
            <Label htmlFor="target">Target Channel (Optional)</Label>
            <Input
              id="target"
              placeholder="@channel_name or -100123456789"
              value={targetChannel}
              onChange={(e) => setTargetChannel(e.target.value)}
            />
            <p className="text-xs text-muted-foreground">
              Leave empty to download only without uploading
            </p>
          </div>

          <Button type="submit" className="w-full" disabled={mutation.isPending}>
            {mutation.isPending ? 'Starting...' : 'Download'}
          </Button>
        </form>
      </CardContent>
    </Card>
  )
}
