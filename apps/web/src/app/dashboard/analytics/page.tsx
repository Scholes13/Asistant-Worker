import { DashboardHeader } from "@/components/dashboard/header"
import { AnalyticsOverview } from "@/components/dashboard/analytics-overview"
import { AnalyticsCharts } from "@/components/dashboard/analytics-charts"

export default function AnalyticsPage() {
  return (
    <div className="space-y-6">
      <DashboardHeader
        heading="Analytics"
        text="Overview of your download and upload activity"
      />

      <AnalyticsOverview />
      
      <div className="grid gap-4 md:grid-cols-1 lg:grid-cols-1">
        <AnalyticsCharts />
      </div>
    </div>
  )
}
