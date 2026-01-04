import { useState, useEffect } from 'react'
import { getDashboardStats } from '../api/api'

export default function Dashboard({ onPageChange }) {
  const [stats, setStats] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadStats()
  }, [])

  const loadStats = async () => {
    try {
      const response = await getDashboardStats()
      setStats(response.data)
    } catch (error) {
      console.error('Error loading stats:', error)
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-gray-500">Loading dashboard...</div>
      </div>
    )
  }

  const statCards = [
    {
      title: 'Total Topics',
      value: stats?.total_topics || 0,
      icon: '📝',
      color: 'bg-blue-500',
      action: () => onPageChange('queue')
    },
    {
      title: 'Queued Topics',
      value: stats?.queued_topics || 0,
      icon: '⏳',
      color: 'bg-yellow-500',
      action: () => onPageChange('queue')
    },
    {
      title: 'Generated Content',
      value: stats?.generated_topics || 0,
      icon: '✅',
      color: 'bg-green-500',
      action: () => onPageChange('compare')
    },
    {
      title: 'Published Articles',
      value: stats?.published_articles || 0,
      icon: '🚀',
      color: 'bg-purple-500',
      action: () => onPageChange('publications')
    },
    {
      title: 'Blogger Posts',
      value: stats?.blogger_publications || 0,
      icon: '📰',
      color: 'bg-orange-500',
      action: () => onPageChange('publications')
    },
    {
      title: 'Medium Posts',
      value: stats?.medium_publications || 0,
      icon: '✍️',
      color: 'bg-teal-500',
      action: () => onPageChange('publications')
    },
  ]

  return (
    <div>
      <div className="mb-8">
        <h2 className="text-3xl font-bold text-gray-900 mb-2">Dashboard</h2>
        <p className="text-gray-600">Overview of your AI blogging automation system</p>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 mb-8">
        {statCards.map((stat, index) => (
          <div
            key={index}
            onClick={stat.action}
            className="card cursor-pointer hover:shadow-lg transition-shadow"
          >
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-600 mb-1">{stat.title}</p>
                <p className="text-3xl font-bold text-gray-900">{stat.value}</p>
              </div>
              <div className={`${stat.color} text-white p-4 rounded-lg text-2xl`}>
                {stat.icon}
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* Additional Info */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="card">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">📈 Content Performance</h3>
          <div className="space-y-3">
            <div className="flex justify-between items-center">
              <span className="text-gray-600">Average Word Count</span>
              <span className="font-semibold">
                {stats?.avg_word_count ? Math.round(stats.avg_word_count) : 'N/A'} words
              </span>
            </div>
            <div className="flex justify-between items-center">
              <span className="text-gray-600">Total Publications</span>
              <span className="font-semibold">{stats?.total_publications || 0}</span>
            </div>
            <div className="flex justify-between items-center">
              <span className="text-gray-600">Publishing Rate</span>
              <span className="font-semibold">
                {stats?.total_topics > 0
                  ? Math.round((stats.published_articles / stats.total_topics) * 100)
                  : 0}%
              </span>
            </div>
          </div>
        </div>

        <div className="card">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">🔧 Quick Actions</h3>
          <div className="space-y-2">
            <button 
              onClick={() => onPageChange('queue')}
              className="btn btn-primary w-full"
            >
              ➕ Add New Topic
            </button>
            <button 
              onClick={() => onPageChange('compare')}
              className="btn btn-secondary w-full"
            >
              🤖 View AI Responses
            </button>
            <button 
              onClick={() => onPageChange('articles')}
              className="btn btn-secondary w-full"
            >
              📄 Manage Articles
            </button>
            <button 
              onClick={() => loadStats()}
              className="btn btn-secondary w-full"
            >
              🔄 Refresh Stats
            </button>
          </div>
        </div>
      </div>

      {/* Workflow Info */}
      <div className="card mt-6 bg-blue-50 border-blue-200">
        <h3 className="text-lg font-semibold text-blue-900 mb-3">📋 Workflow</h3>
        <div className="flex items-center space-x-2 text-sm text-blue-800">
          <span className="badge badge-queued">1. Queue Topics</span>
          <span>→</span>
          <span className="badge badge-generating">2. Generate with AI</span>
          <span>→</span>
          <span className="badge badge-selected">3. Select & Edit</span>
          <span>→</span>
          <span className="badge badge-published">4. Publish</span>
        </div>
      </div>
    </div>
  )
}
