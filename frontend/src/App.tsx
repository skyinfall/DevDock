import { useState, useEffect } from 'react'
import { ServiceList } from './components/ServiceList'
import { Header } from './components/Header'
import { Stats } from './components/Stats'
import { AddServiceModal } from './components/AddServiceModal'
import type { Service, Stats as StatsType } from './types'

function App() {
  const [services, setServices] = useState<Service[]>([])
  const [stats, setStats] = useState<StatsType | null>(null)
  const [loading, setLoading] = useState(true)
  const [showAddModal, setShowAddModal] = useState(false)
  const [showOnlyRunning, setShowOnlyRunning] = useState(false)

  const fetchServices = async () => {
    try {
      const response = await fetch('/api/services')
      const data = await response.json()
      setServices(data)
    } catch (error) {
      console.error('获取服务列表失败:', error)
    }
  }

  const fetchStats = async () => {
    try {
      const response = await fetch('/api/stats')
      const data = await response.json()
      setStats(data)
    } catch (error) {
      console.error('获取统计信息失败:', error)
    }
  }

  const fetchAll = async () => {
    setLoading(true)
    await Promise.all([fetchServices(), fetchStats()])
    setLoading(false)
  }

  useEffect(() => {
    fetchAll()
    // 每 10 秒刷新一次
    const interval = setInterval(fetchAll, 10000)
    return () => clearInterval(interval)
  }, [])

  const handleServiceAction = async (name: string, action: 'start' | 'stop' | 'restart') => {
    try {
      await fetch(`/api/services/${name}/${action}`, { method: 'POST' })
      await fetchAll()
    } catch (error) {
      console.error(`${action} 服务失败:`, error)
    }
  }

  const handleDeleteService = async (name: string) => {
    if (!confirm(`确定要删除服务 "${name}" 吗？`)) return
    try {
      await fetch(`/api/services/${name}`, { method: 'DELETE' })
      await fetchAll()
    } catch (error) {
      console.error('删除服务失败:', error)
    }
  }

  const handleAddService = async (data: {
    name: string
    description: string
    path: string
    frontend_command: string
    backend_command?: string
    backend_path: string
  }) => {
    try {
      const response = await fetch('/api/services', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(data),
      })
      if (response.ok) {
        setShowAddModal(false)
        await fetchAll()
      } else {
        const error = await response.json()
        alert(`添加失败: ${error.detail}`)
      }
    } catch (error) {
      console.error('添加服务失败:', error)
    }
  }

  const filteredServices = showOnlyRunning
    ? services.filter(s => s.status === 'running')
    : services

  return (
    <div className="min-h-screen bg-[var(--bg-primary)]">
      {/* 背景装饰 */}
      <div className="fixed inset-0 overflow-hidden pointer-events-none">
        <div className="absolute -top-40 -right-40 w-80 h-80 bg-dock-500/10 rounded-full blur-3xl" />
        <div className="absolute -bottom-40 -left-40 w-80 h-80 bg-dock-600/10 rounded-full blur-3xl" />
      </div>

      <div className="relative z-10">
        <Header onAddClick={() => setShowAddModal(true)} />
        
        <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          {stats && <Stats stats={stats} />}

          {/* 过滤选项 */}
          <div className="flex items-center justify-between mb-6">
            <h2 className="text-xl font-semibold text-[var(--text-primary)]">
              服务列表
            </h2>
            <label className="flex items-center gap-2 cursor-pointer">
              <input
                type="checkbox"
                checked={showOnlyRunning}
                onChange={(e) => setShowOnlyRunning(e.target.checked)}
                className="w-4 h-4 rounded border-[var(--bg-tertiary)] bg-[var(--bg-secondary)] text-dock-500 focus:ring-dock-500"
              />
              <span className="text-sm text-[var(--text-secondary)]">
                只显示运行中
              </span>
            </label>
          </div>

          {loading ? (
            <div className="flex items-center justify-center py-20">
              <div className="w-8 h-8 border-2 border-dock-500 border-t-transparent rounded-full animate-spin-slow" />
            </div>
          ) : (
            <ServiceList
              services={filteredServices}
              onAction={handleServiceAction}
              onDelete={handleDeleteService}
            />
          )}
        </main>
      </div>

      {showAddModal && (
        <AddServiceModal
          onClose={() => setShowAddModal(false)}
          onSubmit={handleAddService}
        />
      )}
    </div>
  )
}

export default App

