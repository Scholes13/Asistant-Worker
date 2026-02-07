import { Suspense } from "react"
import { DLQTable } from "@/components/dlq/dlq-table"
import { DashboardHeader } from "@/components/dashboard/header"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { ShieldAlert } from "lucide-react"

export default function DLQPage() {
  return (
    <div className="space-y-6">
      <DashboardHeader
        heading="Dead Letter Queue"
        text="Manage failed tasks and potential system issues"
      />

      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Failed Tasks</CardTitle>
            <ShieldAlert className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">-</div>
            <p className="text-xs text-muted-foreground">
              Requiring attention
            </p>
          </CardContent>
        </Card>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Queue Entries</CardTitle>
          <CardDescription>
            List of failed tasks stored in the Dead Letter Queue
          </CardDescription>
        </CardHeader>
        <CardContent>
          <Suspense fallback={<div>Loading table...</div>}>
            <DLQTable />
          </Suspense>
        </CardContent>
      </Card>
    </div>
  )
}
