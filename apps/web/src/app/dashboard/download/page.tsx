import { DownloadForm } from '@/components/download/download-form'
import { DownloadHistory } from '@/components/download/download-history'

export default function DownloadPage() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Download</h1>
        <p className="text-muted-foreground">
          Download videos from YouTube, TikTok, Instagram, and more.
        </p>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <DownloadForm />
        <DownloadHistory />
      </div>
    </div>
  )
}
