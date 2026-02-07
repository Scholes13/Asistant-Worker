import { create } from 'zustand'

export interface MirrorJob {
  id: string
  status: 'queued' | 'running' | 'paused' | 'completed' | 'failed' | 'cancelled'
  source_channel: string
  target_channel: string
  progress: {
    total: number
    processed: number
    success: number
    failed: number
    skipped: number
  }
  current_video?: string
  eta_minutes?: number
  created_at: string
  completed_at?: string
}

interface MirrorState {
  jobs: MirrorJob[]
  activeJob: MirrorJob | null
  setJobs: (jobs: MirrorJob[]) => void
  setActiveJob: (job: MirrorJob | null) => void
  updateJob: (id: string, updates: Partial<MirrorJob>) => void
  addJob: (job: MirrorJob) => void
}

export const useMirrorStore = create<MirrorState>((set) => ({
  jobs: [],
  activeJob: null,
  setJobs: (jobs) => set({ jobs }),
  setActiveJob: (activeJob) => set({ activeJob }),
  updateJob: (id, updates) =>
    set((state) => ({
      jobs: state.jobs.map((job) =>
        job.id === id ? { ...job, ...updates } : job
      ),
      activeJob:
        state.activeJob?.id === id
          ? { ...state.activeJob, ...updates }
          : state.activeJob,
    })),
  addJob: (job) => set((state) => ({ jobs: [job, ...state.jobs] })),
}))
