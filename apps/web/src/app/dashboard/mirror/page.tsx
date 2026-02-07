import { MirrorForm } from '@/components/mirror/mirror-form'
import { MirrorJobsList } from '@/components/mirror/mirror-jobs-list'

export default function MirrorPage() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Channel Mirror</h1>
        <p className="text-muted-foreground">
          Copy videos from one Telegram channel to another.
        </p>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <MirrorForm />
        <MirrorJobsList />
      </div>
    </div>
  )
}
