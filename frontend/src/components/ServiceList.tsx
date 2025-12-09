import { ServiceCard } from './ServiceCard'
import type { Service } from '../types'
import { Inbox } from 'lucide-react'

interface ServiceListProps {
  services: Service[]
  onAction: (name: string, action: 'start' | 'stop' | 'restart') => void
  onDelete: (name: string) => void
}

export function ServiceList({ services, onAction, onDelete }: ServiceListProps) {
  if (services.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center py-20 text-[var(--text-secondary)]">
        <Inbox className="w-16 h-16 mb-4 opacity-50" />
        <p className="text-lg">暂无服务</p>
        <p className="text-sm">点击右上角的"添加服务"按钮添加您的第一个服务</p>
      </div>
    )
  }

  return (
    <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
      {services.map((service, index) => (
        <div
          key={service.name}
          className="animate-fade-in"
          style={{ animationDelay: `${index * 50}ms` }}
        >
          <ServiceCard
            service={service}
            onAction={onAction}
            onDelete={onDelete}
          />
        </div>
      ))}
    </div>
  )
}

