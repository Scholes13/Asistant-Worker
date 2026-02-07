'use client'

import { useState, useEffect } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { createClient } from '@/lib/supabase/client'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { useToast } from '@/hooks/use-toast'
import { WorkerManagement } from '@/components/settings/worker-management'
import { Settings, Key, LogOut } from 'lucide-react'

export default function SettingsPage() {
  const [telegramApiId, setTelegramApiId] = useState('')
  const [telegramApiHash, setTelegramApiHash] = useState('')
  const [botToken, setBotToken] = useState('')
  const { toast } = useToast()
  const queryClient = useQueryClient()
  const supabase = createClient()

  const { data: settings, isLoading } = useQuery({
    queryKey: ['user-settings'],
    queryFn: async () => {
      const { data: { user } } = await supabase.auth.getUser()
      if (!user) throw new Error('Not authenticated')
      
      const { data } = await supabase
        .from('user_settings')
        .select('*')
        .eq('user_id', user.id)
        .single()
      
      return data
    },
  })

  useEffect(() => {
    if (settings) {
      setTelegramApiId(settings.telegram_api_id || '')
      setTelegramApiHash(settings.telegram_api_hash || '')
      setBotToken(settings.bot_token || '')
    }
  }, [settings])

  const mutation = useMutation({
    mutationFn: async () => {
      const { data: { user } } = await supabase.auth.getUser()
      if (!user) throw new Error('Not authenticated')
      
      const { error } = await supabase
        .from('user_settings')
        .upsert({
          user_id: user.id,
          telegram_api_id: telegramApiId,
          telegram_api_hash: telegramApiHash,
          bot_token: botToken,
          updated_at: new Date().toISOString(),
        })
      
      if (error) throw error
    },
    onSuccess: () => {
      toast({
        title: 'Settings saved',
        description: 'Your settings have been updated',
      })
      queryClient.invalidateQueries({ queryKey: ['user-settings'] })
    },
    onError: (error: any) => {
      toast({
        title: 'Error',
        description: error.message || 'Failed to save settings',
        variant: 'destructive',
      })
    },
  })

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    mutation.mutate()
  }

  if (isLoading) {
    return (
      <div className="space-y-6">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">Settings</h1>
          <p className="text-muted-foreground">
            Configure your Telegram API credentials
          </p>
        </div>
        <div className="text-muted-foreground">Loading...</div>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold tracking-tight flex items-center gap-2">
          <Settings className="h-8 w-8" />
          Settings
        </h1>
        <p className="text-muted-foreground">
          Configure your Telegram API credentials and workers
        </p>
      </div>

      {/* Worker Management Section */}
      <WorkerManagement />

      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Key className="h-5 w-5" />
            Telegram API Configuration
          </CardTitle>
          <CardDescription>
            Get your API credentials from{' '}
            <a
              href="https://my.telegram.org/apps"
              target="_blank"
              rel="noopener noreferrer"
              className="text-primary underline"
            >
              my.telegram.org
            </a>
            . These are used as default credentials for new workers.
          </CardDescription>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleSubmit} className="space-y-4">
            <div className="space-y-2">
              <Label htmlFor="api_id">API ID</Label>
              <Input
                id="api_id"
                type="number"
                placeholder="12345678"
                value={telegramApiId}
                onChange={(e) => setTelegramApiId(e.target.value)}
              />
            </div>

            <div className="space-y-2">
              <Label htmlFor="api_hash">API Hash</Label>
              <Input
                id="api_hash"
                type="password"
                placeholder="••••••••••••••••"
                value={telegramApiHash}
                onChange={(e) => setTelegramApiHash(e.target.value)}
              />
            </div>

            <div className="space-y-2">
              <Label htmlFor="bot_token">Default Bot Token (Optional)</Label>
              <Input
                id="bot_token"
                type="password"
                placeholder="123456:ABC-DEF..."
                value={botToken}
                onChange={(e) => setBotToken(e.target.value)}
              />
              <p className="text-xs text-muted-foreground">
                Create a bot with @BotFather to get your token
              </p>
            </div>

            <Button type="submit" disabled={mutation.isPending}>
              {mutation.isPending ? 'Saving...' : 'Save Settings'}
            </Button>
          </form>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <LogOut className="h-5 w-5" />
            Account
          </CardTitle>
          <CardDescription>
            Manage your account settings
          </CardDescription>
        </CardHeader>
        <CardContent>
          <Button
            variant="destructive"
            onClick={async () => {
              await supabase.auth.signOut()
              window.location.href = '/login'
            }}
          >
            Sign Out
          </Button>
        </CardContent>
      </Card>
    </div>
  )
}
