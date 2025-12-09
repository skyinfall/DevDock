import { 
  Play, 
  Square, 
  RotateCw, 
  Trash2, 
  ExternalLink,
  Server,
  Globe,
  Terminal
} from 'lucide-react'
import type { Service, ServiceStatus } from '../types'

interface ServiceCardProps {
  service: Service
  onAction: (name: string, action: 'start' | 'stop' | 'restart') => void
  onDelete: (name: string) => void
}

const statusConfig: Record<ServiceStatus, { label: string; color: string; bgColor: string; dotColor: string }> = {
  stopped: {
    label: '已停止',
    color: 'text-gray-400',
    bgColor: 'bg-gray-500/10',
    dotColor: 'bg-gray-400',
  },
  starting: {
    label: '启动中',
    color: 'text-yellow-400',
    bgColor: 'bg-yellow-500/10',
    dotColor: 'bg-yellow-400 animate-pulse-slow',
  },
  running: {
    label: '运行中',
    color: 'text-green-400',
    bgColor: 'bg-green-500/10',
    dotColor: 'bg-green-400',
  },
  stopping: {
    label: '停止中',
    color: 'text-orange-400',
    bgColor: 'bg-orange-500/10',
    dotColor: 'bg-orange-400 animate-pulse-slow',
  },
  error: {
    label: '异常',
    color: 'text-red-400',
    bgColor: 'bg-red-500/10',
    dotColor: 'bg-red-400',
  },
}

export function ServiceCard({ service, onAction, onDelete }: ServiceCardProps) {
  const status = statusConfig[service.status]
  const isRunning = service.status === 'running'
  const isTransitioning = service.status === 'starting' || service.status === 'stopping'

  return (
    <div className="bg-[var(--bg-secondary)] border border-[var(--bg-tertiary)] rounded-xl overflow-hidden hover:border-dock-500/50 transition-colors">
      {/* 头部 */}
      <div className="p-4 border-b border-[var(--bg-tertiary)]">
        <div className="flex items-start justify-between mb-2">
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 rounded-lg bg-dock-500/20 flex items-center justify-center">
              <Server className="w-4 h-4 text-dock-400" />
            </div>
            <div>
              <h3 className="font-semibold text-[var(--text-primary)]">
                {service.name}
              </h3>
              {service.description && (
                <p className="text-xs text-[var(--text-secondary)] line-clamp-1">
                  {service.description}
                </p>
              )}
            </div>
          </div>
          
          {/* 状态标签 */}
          <div className={`flex items-center gap-1.5 px-2 py-1 rounded-full ${status.bgColor}`}>
            <div className={`w-1.5 h-1.5 rounded-full ${status.dotColor}`} />
            <span className={`text-xs font-medium ${status.color}`}>
              {status.label}
            </span>
          </div>
        </div>
      </div>

      {/* 端口信息 */}
      <div className="p-4 space-y-2">
        {service.frontend && (
          <div className="flex items-center justify-between text-sm">
            <div className="flex items-center gap-2 text-[var(--text-secondary)]">
              <Globe className="w-4 h-4" />
              <span>前端</span>
            </div>
            <span className="font-mono text-[var(--text-primary)]">
              :{service.frontend.port || '---'}
            </span>
          </div>
        )}
        {service.backend && (
          <div className="flex items-center justify-between text-sm">
            <div className="flex items-center gap-2 text-[var(--text-secondary)]">
              <Terminal className="w-4 h-4" />
              <span>后端</span>
            </div>
            <span className="font-mono text-[var(--text-primary)]">
              :{service.backend.port || '---'}
            </span>
          </div>
        )}
        
        {/* 访问链接 */}
        {isRunning && (
          <a
            href={service.route_path + '/'}
            target="_blank"
            rel="noopener noreferrer"
            className="flex items-center gap-2 text-sm text-dock-400 hover:text-dock-300 transition-colors mt-2"
          >
            <ExternalLink className="w-4 h-4" />
            <span>访问服务</span>
          </a>
        )}
      </div>

      {/* 操作按钮 */}
      <div className="px-4 py-3 bg-[var(--bg-primary)]/50 border-t border-[var(--bg-tertiary)] flex items-center justify-between">
        <div className="flex items-center gap-1">
          {!isRunning && service.status !== 'starting' && (
            <button
              onClick={() => onAction(service.name, 'start')}
              disabled={isTransitioning}
              className="p-2 rounded-lg hover:bg-green-500/20 text-green-400 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
              title="启动"
            >
              <Play className="w-4 h-4" />
            </button>
          )}
          {isRunning && (
            <button
              onClick={() => onAction(service.name, 'stop')}
              disabled={isTransitioning}
              className="p-2 rounded-lg hover:bg-red-500/20 text-red-400 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
              title="停止"
            >
              <Square className="w-4 h-4" />
            </button>
          )}
          <button
            onClick={() => onAction(service.name, 'restart')}
            disabled={isTransitioning || !isRunning}
            className="p-2 rounded-lg hover:bg-yellow-500/20 text-yellow-400 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
            title="重启"
          >
            <RotateCw className="w-4 h-4" />
          </button>
        </div>
        
        <button
          onClick={() => onDelete(service.name)}
          className="p-2 rounded-lg hover:bg-red-500/20 text-[var(--text-secondary)] hover:text-red-400 transition-colors"
          title="删除"
        >
          <Trash2 className="w-4 h-4" />
        </button>
      </div>
    </div>
  )
}

