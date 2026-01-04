import { useState, useEffect } from 'react'
import { toast } from 'react-hot-toast'
import { getPublications, getArticles } from '../api/api'
import { format } from 'date-fns'

export default function Publications() {
  const [publications, setPublications] = useState([])
  const [articles, setArticles] = useState({})
  const [filterPlatform, setFilterPlatform] = useState('all')
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadPublications()
  }, [filterPlatform])

  const loadPublications = async () => {
    try {
      const platform = filterPlatform === 'all' ? null : filterPlatform
      const [pubsResponse, articlesResponse] = await Promise.all([
        getPublications(platform, 'published'),
        getArticles()
      ])
      
      setPublications(pubsResponse.data)
      
      // Create a map of articles for easy lookup
      const articlesMap = {}
      articlesResponse.data.forEach(article => {
        articlesMap[article.id] = article
      })
      setArticles(articlesMap)
    } catch (error) {
      toast.error('Failed to load publications')
      console.error(error)
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return <div className="text-center py-12">Loading publications...</div>
  }

  const platformColors = {
    blogger: 'bg-orange-100 text-orange-800',
    medium: 'bg-teal-100 text-teal-800'
  }

  const platformIcons = {
    blogger: '📰',
    medium: '✍️'
  }

  return (
    <div>
      <div className="mb-6">
        <h2 className="text-3xl font-bold text-gray-900 mb-2">Publications</h2>
        <p className="text-gray-600">Track all your published articles</p>
      </div>

      {/* Filters */}
      <div className="card mb-6">
        <div className="flex items-center gap-4">
          <label className="font-medium text-gray-900">Platform:</label>
          <div className="flex gap-2">
            <button
              onClick={() => setFilterPlatform('all')}
              className={`px-4 py-2 rounded-lg ${
                filterPlatform === 'all'
                  ? 'bg-primary-600 text-white'
                  : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
              }`}
            >
              All ({publications.length})
            </button>
            <button
              onClick={() => setFilterPlatform('blogger')}
              className={`px-4 py-2 rounded-lg ${
                filterPlatform === 'blogger'
                  ? 'bg-orange-600 text-white'
                  : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
              }`}
            >
              📰 Blogger
            </button>
            <button
              onClick={() => setFilterPlatform('medium')}
              className={`px-4 py-2 rounded-lg ${
                filterPlatform === 'medium'
                  ? 'bg-teal-600 text-white'
                  : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
              }`}
            >
              ✍️ Medium
            </button>
          </div>
        </div>
      </div>

      {/* Publications List */}
      {publications.length === 0 ? (
        <div className="card text-center py-12">
          <p className="text-gray-500 mb-4">No publications yet</p>
          <p className="text-sm text-gray-400">
            Publish articles from the Articles page to see them here
          </p>
        </div>
      ) : (
        <div className="space-y-4">
          {publications.map(pub => {
            const article = articles[pub.article_id]
            return (
              <div key={pub.id} className="card hover:shadow-lg transition-shadow">
                <div className="flex justify-between items-start">
                  <div className="flex-1">
                    <div className="flex items-center gap-3 mb-2">
                      <span className={`badge ${platformColors[pub.platform]}`}>
                        {platformIcons[pub.platform]} {pub.platform.toUpperCase()}
                      </span>
                      <span className="badge badge-published">Published</span>
                    </div>
                    
                    <h3 className="text-lg font-semibold text-gray-900 mb-2">
                      {article?.title || 'Article'}
                    </h3>
                    
                    {pub.url && (
                      <a
                        href={pub.url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="text-primary-600 hover:text-primary-700 text-sm mb-2 inline-block"
                      >
                        🔗 View Published Article →
                      </a>
                    )}
                    
                    <div className="flex items-center gap-4 text-sm text-gray-600 mt-2">
                      <span>
                        📅 {pub.published_at 
                          ? format(new Date(pub.published_at), 'MMM d, yyyy h:mm a')
                          : 'Date unknown'}
                      </span>
                      {pub.platform_post_id && (
                        <span className="text-xs text-gray-400">
                          ID: {pub.platform_post_id}
                        </span>
                      )}
                    </div>
                  </div>
                  
                  {pub.url && (
                    <a
                      href={pub.url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="btn btn-primary btn-sm"
                    >
                      👁️ View
                    </a>
                  )}
                </div>
              </div>
            )
          })}
        </div>
      )}

      {/* Summary Stats */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mt-8">
        <div className="card bg-orange-50 border-orange-200">
          <div className="text-center">
            <div className="text-3xl mb-2">📰</div>
            <div className="text-2xl font-bold text-orange-900">
              {publications.filter(p => p.platform === 'blogger').length}
            </div>
            <div className="text-sm text-orange-700">Blogger Posts</div>
          </div>
        </div>
        
        <div className="card bg-teal-50 border-teal-200">
          <div className="text-center">
            <div className="text-3xl mb-2">✍️</div>
            <div className="text-2xl font-bold text-teal-900">
              {publications.filter(p => p.platform === 'medium').length}
            </div>
            <div className="text-sm text-teal-700">Medium Posts</div>
          </div>
        </div>
        
        <div className="card bg-purple-50 border-purple-200">
          <div className="text-center">
            <div className="text-3xl mb-2">🎯</div>
            <div className="text-2xl font-bold text-purple-900">
              {publications.length}
            </div>
            <div className="text-sm text-purple-700">Total Publications</div>
          </div>
        </div>
      </div>
    </div>
  )
}
