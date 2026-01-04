import { useState, useEffect } from 'react'
import { toast } from 'react-hot-toast'
import { getArticles, updateArticle, publishArticle } from '../api/api'
import { format } from 'date-fns'
import ReactMarkdown from 'react-markdown'

export default function Articles({ onPageChange }) {
  const [articles, setArticles] = useState([])
  const [selectedArticle, setSelectedArticle] = useState(null)
  const [editMode, setEditMode] = useState(false)
  const [editedContent, setEditedContent] = useState('')
  const [editedTitle, setEditedTitle] = useState('')
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadArticles()
  }, [])

  const loadArticles = async () => {
    try {
      const response = await getArticles()
      setArticles(response.data)
      if (response.data.length > 0 && !selectedArticle) {
        setSelectedArticle(response.data[0])
      }
    } catch (error) {
      toast.error('Failed to load articles')
      console.error(error)
    } finally {
      setLoading(false)
    }
  }

  const handleEdit = () => {
    setEditMode(true)
    setEditedTitle(selectedArticle.title)
    setEditedContent(selectedArticle.edited_content)
  }

  const handleSave = async () => {
    try {
      await updateArticle(selectedArticle.id, {
        title: editedTitle,
        edited_content: editedContent
      })
      toast.success('Article updated!')
      setEditMode(false)
      loadArticles()
    } catch (error) {
      toast.error('Failed to update article')
      console.error(error)
    }
  }

  const handlePublish = async (platform) => {
    try {
      await publishArticle(selectedArticle.id, platform)
      toast.success(`Publishing to ${platform}...`)
      setTimeout(() => loadArticles(), 2000)
    } catch (error) {
      toast.error(`Failed to publish to ${platform}`)
      console.error(error)
    }
  }

  const handleSchedule = async (date) => {
    try {
      await updateArticle(selectedArticle.id, {
        scheduled_publish_date: date,
        status: 'scheduled'
      })
      toast.success('Article scheduled!')
      loadArticles()
    } catch (error) {
      toast.error('Failed to schedule article')
      console.error(error)
    }
  }

  if (loading) {
    return <div className="text-center py-12">Loading articles...</div>
  }

  if (articles.length === 0) {
    return (
      <div className="card text-center py-12">
        <h3 className="text-lg font-semibold text-gray-900 mb-2">No Articles Yet</h3>
        <p className="text-gray-600 mb-4">Select AI-generated content to create articles</p>
        <button
          onClick={() => onPageChange('compare')}
          className="btn btn-primary"
        >
          Compare AI Responses
        </button>
      </div>
    )
  }

  const getPublicationStatus = (article, platform) => {
    const pub = article.publications?.find(p => p.platform === platform)
    if (!pub) return { status: 'not_published', color: 'gray' }
    if (pub.status === 'published') return { status: 'published', color: 'green', url: pub.url }
    if (pub.status === 'pending') return { status: 'pending', color: 'yellow' }
    return { status: 'failed', color: 'red' }
  }

  return (
    <div>
      <div className="mb-6">
        <h2 className="text-3xl font-bold text-gray-900 mb-2">Articles</h2>
        <p className="text-gray-600">Edit and publish your selected articles</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
        {/* Articles List */}
        <div className="lg:col-span-1">
          <div className="card space-y-2">
            <h3 className="font-semibold text-gray-900 mb-3">Articles ({articles.length})</h3>
            {articles.map(article => (
              <button
                key={article.id}
                onClick={() => {
                  setSelectedArticle(article)
                  setEditMode(false)
                }}
                className={`w-full text-left px-4 py-3 rounded-lg transition-colors ${
                  selectedArticle?.id === article.id
                    ? 'bg-primary-50 border-2 border-primary-500'
                    : 'bg-gray-50 hover:bg-gray-100 border-2 border-transparent'
                }`}
              >
                <div className="font-medium text-sm text-gray-900 mb-1 line-clamp-2">
                  {article.title}
                </div>
                <div className="flex items-center gap-2 text-xs">
                  <span className={`badge badge-${article.status}`}>
                    {article.status}
                  </span>
                </div>
              </button>
            ))}
          </div>
        </div>

        {/* Article Editor/Preview */}
        <div className="lg:col-span-3">
          {selectedArticle && (
            <div className="card">
              {/* Header */}
              <div className="flex justify-between items-start mb-6 pb-6 border-b border-gray-200">
                <div className="flex-1">
                  {editMode ? (
                    <input
                      type="text"
                      value={editedTitle}
                      onChange={(e) => setEditedTitle(e.target.value)}
                      className="input text-2xl font-bold"
                      placeholder="Article Title"
                    />
                  ) : (
                    <h3 className="text-2xl font-bold text-gray-900 mb-2">
                      {selectedArticle.title}
                    </h3>
                  )}
                  <div className="flex items-center gap-2 mt-2">
                    <span className={`badge badge-${selectedArticle.status}`}>
                      {selectedArticle.status}
                    </span>
                    {selectedArticle.scheduled_publish_date && (
                      <span className="text-sm text-gray-600">
                        📅 Scheduled: {format(new Date(selectedArticle.scheduled_publish_date), 'MMM d, yyyy h:mm a')}
                      </span>
                    )}
                  </div>
                </div>
                <div className="flex gap-2 ml-4">
                  {editMode ? (
                    <>
                      <button onClick={handleSave} className="btn btn-success btn-sm">
                        💾 Save
                      </button>
                      <button
                        onClick={() => setEditMode(false)}
                        className="btn btn-secondary btn-sm"
                      >
                        Cancel
                      </button>
                    </>
                  ) : (
                    <button onClick={handleEdit} className="btn btn-primary btn-sm">
                      ✏️ Edit
                    </button>
                  )}
                </div>
              </div>

              {/* Publishing Status */}
              <div className="mb-6 p-4 bg-gray-50 rounded-lg">
                <h4 className="font-semibold text-gray-900 mb-3">Publication Status</h4>
                <div className="grid grid-cols-2 gap-4">
                  {['blogger', 'medium'].map(platform => {
                    const status = getPublicationStatus(selectedArticle, platform)
                    return (
                      <div key={platform} className="flex items-center justify-between">
                        <span className="font-medium capitalize">{platform}</span>
                        {status.status === 'published' ? (
                          <a
                            href={status.url}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="text-green-600 hover:text-green-700 text-sm"
                          >
                            ✅ Published →
                          </a>
                        ) : status.status === 'pending' ? (
                          <span className="text-yellow-600 text-sm">⏳ Publishing...</span>
                        ) : (
                          <button
                            onClick={() => handlePublish(platform)}
                            className="btn btn-sm btn-success"
                            disabled={editMode}
                          >
                            🚀 Publish
                          </button>
                        )}
                      </div>
                    )
                  })}
                </div>
              </div>

              {/* Scheduling */}
              {selectedArticle.status === 'draft' && !editMode && (
                <div className="mb-6 p-4 bg-blue-50 rounded-lg border border-blue-200">
                  <h4 className="font-semibold text-blue-900 mb-3">📅 Schedule Publishing</h4>
                  <div className="flex gap-3">
                    <input
                      type="datetime-local"
                      className="input flex-1"
                      onChange={(e) => handleSchedule(e.target.value)}
                    />
                    <button
                      onClick={() => {
                        const both = ['blogger', 'medium']
                        both.forEach(p => handlePublish(p))
                      }}
                      className="btn btn-success"
                    >
                      🚀 Publish to Both Now
                    </button>
                  </div>
                </div>
              )}

              {/* Content */}
              <div className="prose max-w-none">
                {editMode ? (
                  <textarea
                    value={editedContent}
                    onChange={(e) => setEditedContent(e.target.value)}
                    className="input font-mono text-sm"
                    rows="30"
                    placeholder="Article content in Markdown format..."
                  />
                ) : (
                  <ReactMarkdown>{selectedArticle.edited_content}</ReactMarkdown>
                )}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
