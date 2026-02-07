import { MirrorJobDetail } from "@/components/mirror/mirror-job-detail"

export default function JobDetailPage({ params }: { params: { id: string } }) {
  return <MirrorJobDetail jobId={params.id} />
}
