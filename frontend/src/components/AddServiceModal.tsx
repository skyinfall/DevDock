import { useState } from 'react'
import { X } from 'lucide-react'

interface AddServiceModalProps {
  onClose: () => void
  onSubmit: (data: {
    name: string
    description: string
    path: string
    frontend_command: string
    backend_command?: string
    backend_path: string
  }) => void
}

export function AddServiceModal({ onClose, onSubmit }: AddServiceModalProps) {
  const [formData, setFormData] = useState({
    name: '',
    description: '',
    path: '',
    frontend_command: 'npm run dev',
    backend_command: '',
    backend_path: './backend',
  })

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    onSubmit({
      ...formData,
      backend_command: formData.backend_command || undefined,
    })
  }

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
      {/* 背景遮罩 */}
      <div 
        className="absolute inset-0 bg-black/60 backdrop-blur-sm"
        onClick={onClose}
      />
      
      {/* 模态框 */}
      <div className="relative w-full max-w-lg bg-[var(--bg-secondary)] border border-[var(--bg-tertiary)] rounded-xl shadow-2xl animate-fade-in">
        {/* 头部 */}
        <div className="flex items-center justify-between p-4 border-b border-[var(--bg-tertiary)]">
          <h2 className="text-lg font-semibold text-[var(--text-primary)]">
            添加新服务
          </h2>
          <button
            onClick={onClose}
            className="p-1 rounded-lg hover:bg-[var(--bg-tertiary)] text-[var(--text-secondary)] transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* 表单 */}
        <form onSubmit={handleSubmit} className="p-4 space-y-4">
          {/* 服务名称 */}
          <div>
            <label className="block text-sm font-medium text-[var(--text-secondary)] mb-1.5">
              服务名称 *
            </label>
            <input
              type="text"
              value={formData.name}
              onChange={(e) => setFormData({ ...formData, name: e.target.value.toLowerCase().replace(/[^a-z0-9-]/g, '-') })}
              placeholder="my-app"
              required
              className="w-full px-3 py-2 bg-[var(--bg-primary)] border border-[var(--bg-tertiary)] rounded-lg text-[var(--text-primary)] placeholder-[var(--text-secondary)]/50 focus:outline-none focus:border-dock-500 transition-colors"
            />
            <p className="mt-1 text-xs text-[var(--text-secondary)]">
              只允许小写字母、数字和连字符
            </p>
          </div>

          {/* 描述 */}
          <div>
            <label className="block text-sm font-medium text-[var(--text-secondary)] mb-1.5">
              描述
            </label>
            <input
              type="text"
              value={formData.description}
              onChange={(e) => setFormData({ ...formData, description: e.target.value })}
              placeholder="服务描述（可选）"
              className="w-full px-3 py-2 bg-[var(--bg-primary)] border border-[var(--bg-tertiary)] rounded-lg text-[var(--text-primary)] placeholder-[var(--text-secondary)]/50 focus:outline-none focus:border-dock-500 transition-colors"
            />
          </div>

          {/* 项目路径 */}
          <div>
            <label className="block text-sm font-medium text-[var(--text-secondary)] mb-1.5">
              项目路径 *
            </label>
            <input
              type="text"
              value={formData.path}
              onChange={(e) => setFormData({ ...formData, path: e.target.value })}
              placeholder="/path/to/your/project"
              required
              className="w-full px-3 py-2 bg-[var(--bg-primary)] border border-[var(--bg-tertiary)] rounded-lg text-[var(--text-primary)] placeholder-[var(--text-secondary)]/50 focus:outline-none focus:border-dock-500 transition-colors font-mono text-sm"
            />
          </div>

          {/* 前端启动命令 */}
          <div>
            <label className="block text-sm font-medium text-[var(--text-secondary)] mb-1.5">
              前端启动命令
            </label>
            <input
              type="text"
              value={formData.frontend_command}
              onChange={(e) => setFormData({ ...formData, frontend_command: e.target.value })}
              placeholder="npm run dev"
              className="w-full px-3 py-2 bg-[var(--bg-primary)] border border-[var(--bg-tertiary)] rounded-lg text-[var(--text-primary)] placeholder-[var(--text-secondary)]/50 focus:outline-none focus:border-dock-500 transition-colors font-mono text-sm"
            />
          </div>

          {/* 后端启动命令 */}
          <div>
            <label className="block text-sm font-medium text-[var(--text-secondary)] mb-1.5">
              后端启动命令（可选）
            </label>
            <input
              type="text"
              value={formData.backend_command}
              onChange={(e) => setFormData({ ...formData, backend_command: e.target.value })}
              placeholder="python -m uvicorn main:app --reload"
              className="w-full px-3 py-2 bg-[var(--bg-primary)] border border-[var(--bg-tertiary)] rounded-lg text-[var(--text-primary)] placeholder-[var(--text-secondary)]/50 focus:outline-none focus:border-dock-500 transition-colors font-mono text-sm"
            />
          </div>

          {/* 后端目录 */}
          <div>
            <label className="block text-sm font-medium text-[var(--text-secondary)] mb-1.5">
              后端目录（相对于项目路径）
            </label>
            <input
              type="text"
              value={formData.backend_path}
              onChange={(e) => setFormData({ ...formData, backend_path: e.target.value })}
              placeholder="./backend"
              className="w-full px-3 py-2 bg-[var(--bg-primary)] border border-[var(--bg-tertiary)] rounded-lg text-[var(--text-primary)] placeholder-[var(--text-secondary)]/50 focus:outline-none focus:border-dock-500 transition-colors font-mono text-sm"
            />
          </div>

          {/* 按钮 */}
          <div className="flex items-center justify-end gap-3 pt-4">
            <button
              type="button"
              onClick={onClose}
              className="px-4 py-2 text-sm text-[var(--text-secondary)] hover:text-[var(--text-primary)] transition-colors"
            >
              取消
            </button>
            <button
              type="submit"
              className="px-4 py-2 bg-dock-500 hover:bg-dock-600 text-white rounded-lg text-sm font-medium transition-colors"
            >
              添加服务
            </button>
          </div>
        </form>
      </div>
    </div>
  )
}

