export type ServiceStatus = 'stopped' | 'starting' | 'running' | 'stopping' | 'error'

export interface FrontendConfig {
  command: string
  port: number | null
  env: Record<string, string>
  pid: number | null
  status: ServiceStatus
}

export interface BackendConfig {
  command: string | null
  path: string
  port: number | null
  env: Record<string, string>
  pid: number | null
  status: ServiceStatus
}

export interface Service {
  name: string
  description: string
  path: string
  enabled: boolean
  status: ServiceStatus
  route_path: string
  frontend: FrontendConfig | null
  backend: BackendConfig | null
}

export interface Stats {
  total: number
  running: number
  stopped: number
  error: number
}

