// Mirror Types
export type DestinationType = 'telegram' | 'local' | 'both' | 'download_only'

export interface MirrorJob {
  id: string
  user_id: string
  source_channel: string
  source_channel_name?: string
  target_channel?: string
  target_channel_name?: string
  status: MirrorJobStatus
  total_videos: number
  processed_count: number
  success_count: number
  failed_count: number
  current_video_title?: string
  error_message?: string
  destination_type: DestinationType
  download_worker_id?: string
  upload_worker_id?: string
  local_storage_path?: string
  started_at?: string
  completed_at?: string
  created_at: string
  updated_at: string
}

export type MirrorJobStatus = 
  | 'queued'
  | 'running'
  | 'paused'
  | 'completed'
  | 'failed'
  | 'cancelled'

export interface MirrorStartRequest {
  source_channel: string
  target_channel?: string
  skip_existing?: boolean
  video_limit?: number
  destination_type?: DestinationType
  download_worker_id?: string
  upload_worker_id?: string
  local_storage_path?: string
}

export interface MirrorJobResponse {
  job_id: string
  status: MirrorJobStatus
  message: string
}

export interface MirrorJobProgress {
  total: number
  processed: number
  success: number
  failed: number
  current_video?: string
}

// Download Types
export interface DownloadLog {
  id: string
  user_id: string
  url: string
  platform: string
  title?: string
  thumbnail_url?: string
  file_size?: number
  file_path?: string
  status: DownloadStatus
  target_channel?: string
  message_id?: number
  error_message?: string
  created_at: string
  updated_at: string
}

export type DownloadStatus = 
  | 'queued'
  | 'downloading'
  | 'uploading'
  | 'completed'
  | 'failed'

export interface DownloadRequest {
  url: string
  target_channel?: string
  quality?: 'best' | '1080p' | '720p' | '480p'
}

export interface DownloadResponse {
  download_id: string
  platform: string
  status: DownloadStatus
  message: string
}

// Sync Types
export interface SyncRule {
  id: string
  user_id: string
  source_channel: string
  source_channel_name?: string
  target_channel?: string
  target_channel_name?: string
  is_active: boolean
  is_paused: boolean
  last_synced_message_id?: number
  total_synced: number
  destination_type?: DestinationType
  download_worker_id?: string
  upload_worker_id?: string
  local_storage_path?: string
  created_at: string
  updated_at: string
}

export interface SyncRuleRequest {
  source_channel: string
  target_channel?: string
  destination_type?: DestinationType
  download_worker_id?: string
  upload_worker_id?: string
  local_storage_path?: string
}

export interface SyncRuleResponse {
  rule_id: string
  message: string
}

// User Types
export interface Profile {
  id: string
  email: string
  full_name?: string
  avatar_url?: string
  telegram_connected: boolean
  created_at: string
  updated_at: string
}

export interface UserSettings {
  user_id: string
  telegram_api_id?: string
  telegram_api_hash?: string
  bot_token?: string
  session_string?: string
  default_quality: string
  anti_ban_enabled: boolean
  night_mode_enabled: boolean
  night_mode_start: string
  night_mode_end: string
  min_delay_seconds: number
  max_delay_seconds: number
  created_at: string
  updated_at: string
}

// Stats Types
export interface DashboardStats {
  total_downloads: number
  total_uploads: number
  total_mirrors: number
  total_data_transferred: number // in bytes
  active_jobs: number
  active_sync_rules: number
}

// API Response Types
export interface ApiResponse<T> {
  data: T
  message?: string
  error?: string
}

export interface PaginatedResponse<T> {
  items: T[]
  total: number
  page: number
  page_size: number
  has_more: boolean
}

// Worker Types
export type WorkerStatus = 'connected' | 'disconnected' | 'connecting' | 'error' | 'flood_wait'

export interface TelegramWorker {
  id: string
  user_id: string
  name: string
  description?: string
  account_type: 'userbot' | 'bot'
  session_string?: string
  bot_token?: string
  phone_number?: string
  
  // Telegram info
  telegram_id?: number
  username?: string
  first_name?: string
  last_name?: string
  
  // Status
  status: WorkerStatus  // computed from backend
  is_active: boolean
  is_connected: boolean
  connection_error?: string
  
  // Capabilities
  can_download: boolean
  can_upload: boolean
  priority: number
  
  // Stats
  current_job_id?: string
  total_downloads: number
  total_uploads: number
  total_errors: number
  last_active_at?: string
  last_connected_at?: string
  last_used_at?: string
  flood_wait_until?: string
  
  created_at: string
  updated_at: string
}

export interface WorkerCreateRequest {
  name: string
  session_string?: string
  bot_token?: string
  phone_number?: string
}

export interface WorkerUpdateRequest {
  name?: string
  session_string?: string
  bot_token?: string
  is_active?: boolean
}

export interface WorkerStats {
  worker_id: string
  total_downloads: number
  total_uploads: number
  total_errors: number
  avg_speed_mbps?: number
  uptime_hours?: number
  last_error?: string
}

// DLQ Types
export type DLQStatus = 'failed' | 'retrying' | 'abandoned' | 'resolved'

export interface DLQEntry {
  id: string
  job_id?: string
  user_id: string
  task_name: string
  task_args?: Record<string, any>
  task_kwargs?: Record<string, any>
  error_type: string
  error_message: string
  error_traceback?: string
  retry_count: number
  max_retries: number
  status: DLQStatus
  resolution_note?: string
  worker_id?: string
  source_data?: Record<string, any>
  created_at: string
  updated_at: string
  resolved_at?: string
  last_retry_at?: string
}

export interface DLQListResponse {
  entries: DLQEntry[]
  total: number
  page: number
  page_size: number
}
