import { SyncRuleForm } from '@/components/sync/sync-rule-form'
import { SyncRulesList } from '@/components/sync/sync-rules-list'

export default function SyncPage() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Auto-Sync</h1>
        <p className="text-muted-foreground">
          Set up automatic syncing between channel pairs.
        </p>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <SyncRuleForm />
        <SyncRulesList />
      </div>
    </div>
  )
}
