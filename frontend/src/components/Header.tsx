import { Box, Plus } from 'lucide-react'

interface HeaderProps {
  onAddClick: () => void
}

export function Header({ onAddClick }: HeaderProps) {
  return (
    <header className="border-b border-[var(--bg-tertiary)] bg-[var(--bg-secondary)]/80 backdrop-blur-sm sticky top-0 z-20">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          {/* Logo */}
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-lg bg-gradient-to-br from-dock-400 to-dock-600 flex items-center justify-center">
              <Box className="w-6 h-6 text-white" />
            </div>
            <div>
              <h1 className="text-xl font-bold text-[var(--text-primary)]">
                DevDock
              </h1>
              <p className="text-xs text-[var(--text-secondary)]">
                服务管理平台
              </p>
            </div>
          </div>

          {/* Actions */}
          <button
            onClick={onAddClick}
            className="flex items-center gap-2 px-4 py-2 bg-dock-500 hover:bg-dock-600 text-white rounded-lg transition-colors"
          >
            <Plus className="w-4 h-4" />
            <span className="text-sm font-medium">添加服务</span>
          </button>
        </div>
      </div>
    </header>
  )
}

