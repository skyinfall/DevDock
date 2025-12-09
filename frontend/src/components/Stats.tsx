import { Activity, CheckCircle, XCircle, AlertTriangle } from 'lucide-react'
import type { Stats as StatsType } from '../types'

interface StatsProps {
  stats: StatsType
}

export function Stats({ stats }: StatsProps) {
  const items = [
    {
      label: '总服务数',
      value: stats.total,
      icon: Activity,
      color: 'text-dock-400',
      bgColor: 'bg-dock-500/10',
    },
    {
      label: '运行中',
      value: stats.running,
      icon: CheckCircle,
      color: 'text-green-400',
      bgColor: 'bg-green-500/10',
    },
    {
      label: '已停止',
      value: stats.stopped,
      icon: XCircle,
      color: 'text-gray-400',
      bgColor: 'bg-gray-500/10',
    },
    {
      label: '异常',
      value: stats.error,
      icon: AlertTriangle,
      color: 'text-red-400',
      bgColor: 'bg-red-500/10',
    },
  ]

  return (
    <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
      {items.map((item) => (
        <div
          key={item.label}
          className="bg-[var(--bg-secondary)] border border-[var(--bg-tertiary)] rounded-xl p-4 animate-fade-in"
        >
          <div className="flex items-center gap-3">
            <div className={`w-10 h-10 rounded-lg ${item.bgColor} flex items-center justify-center`}>
              <item.icon className={`w-5 h-5 ${item.color}`} />
            </div>
            <div>
              <p className="text-2xl font-bold text-[var(--text-primary)]">
                {item.value}
              </p>
              <p className="text-xs text-[var(--text-secondary)]">
                {item.label}
              </p>
            </div>
          </div>
        </div>
      ))}
    </div>
  )
}

