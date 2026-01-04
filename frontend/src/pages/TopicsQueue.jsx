import { useState, useEffect } from 'react'
import { toast } from 'react-hot-toast'
import { getTopics, createTopic, deleteTopic, generateContent, updateTopic } from '../api/api'
import { format } from 'date-fns'

export default function TopicsQueue({ onPageChange }) {
  const [topics, setTopics] = useState([])
  const [loading, setLoading] = useState(true)
  const [showAddModal, setShowAddModal] = useState(false)
  const [newTopic, setNewTopic] = useState({
    title: '',
    description: '',
    keywords: '',
    scheduled_date: ''
  })

  useEffect(() => {
    loadTopics()
  }, [])

  const loadTopics = async () => {
    try {
      const response = await getTopics()
      setTopics(response.data)
    } catch (error) {
      toast.error('Failed to load topics')
      console.error(error)
    } finally {
      setLoading(false)
    }
  }

  const handleCreateTopic = async (e) => {
    e.preventDefault()
    try {
      await createTopic(newTopic)
      toast.success('Topic added to queue!')
      setShowAddModal(false)
      setNewTopic({ title: '', description: '', keywords: '', scheduled_date: '' })
      loadTopics()
    } catch (error) {
      toast.error('Failed to create topic')
      console.error(error)
    }
  }

  const handleGenerate = async (topicId) => {
    try {
      await generateContent(topicId)
      toast.success('Content generation started! Check back in a few minutes.')
      loadTopics()
    } catch (error) {
      toast.error('Failed to start generation')
      console.error(error)
    }
  }

  const handleDelete = async (topicId) => {
    if (!confirm('Are you sure you want to delete this topic?')) return
    
    try {
      await deleteTopic(topicId)
      toast.success('Topic deleted')
      loadTopics()
    } catch (error) {
      toast.error('Failed to delete topic')
      console.error(error)
    }
  }

  const getStatusBadge = (status) => {
    const badges = {
      queued: 'badge-queued',
      generating: 'badge-generating',
      generated: 'badge-generated',
      selected: 'badge-selected',
      published: 'badge-published',
    }
    return `badge ${badges[status] || 'badge-queued'}`
  }

  if (loading) {
    return <div className="text-center py-12">Loading topics...</div>
  }

  return (
    <div>
      <div className="flex justify-between items-center mb-8">
        <div>
          <h2 className="text-3xl font-bold text-gray-900 mb-2">Topics Queue</h2>
          <p className="text-gray-600">Manage your blog topics and generate content</p>
        </div>
        <button
          onClick={() => setShowAddModal(true)}
          className="btn btn-primary"
        >
          ➕ Add New Topic
        </button>
      </div>

      {/* Topics List */}
      <div className="space-y-4">
        {topics.length === 0 ? (
          <div className="card text-center py-12">
            <p className="text-gray-500 mb-4">No topics in queue yet</p>
            <button
              onClick={() => setShowAddModal(true)}
              className="btn btn-primary"
            >
              Add Your First Topic
            </button>
          </div>
        ) : (
          topics.map((topic) => (
            <div key={topic.id} className="card hover:shadow-lg transition-shadow">
              <div className="flex justify-between items-start">
                <div className="flex-1">
                  <div className="flex items-center gap-3 mb-2">
                    <h3 className="text-lg font-semibold text-gray-900">{topic.title}</h3>
                    <span className={getStatusBadge(topic.status)}>
                      {topic.status}
                    </span>
                  </div>
                  {topic.description && (
                    <p className="text-gray-600 mb-2">{topic.description}</p>
                  )}
                  {topic.keywords && (
                    <p className="text-sm text-gray-500 mb-2">
                      🏷️ Keywords: {topic.keywords}
                    </p>
                  )}
                  <p className="text-xs text-gray-400">
                    Created: {format(new Date(topic.created_at), 'MMM d, yyyy')}
                    {topic.scheduled_date && ` • Scheduled: ${format(new Date(topic.scheduled_date), 'MMM d, yyyy')}`}
                  </p>
                </div>
                <div className="flex gap-2 ml-4">
                  {topic.status === 'queued' && (
                    <button
                      onClick={() => handleGenerate(topic.id)}
                      className="btn btn-primary btn-sm"
                    >
                      🤖 Generate
                    </button>
                  )}
                  {topic.status === 'generated' && (
                    <button
                      onClick={() => onPageChange('compare')}
                      className="btn btn-success btn-sm"
                    >
                      👀 Compare AI
                    </button>
                  )}
                  <button
                    onClick={() => handleDelete(topic.id)}
                    className="btn btn-danger btn-sm"
                  >
                    🗑️
                  </button>
                </div>
              </div>
            </div>
          ))
        )}
      </div>

      {/* Add Topic Modal */}
      {showAddModal && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg p-8 max-w-2xl w-full mx-4 max-h-[90vh] overflow-y-auto">
            <h3 className="text-2xl font-bold text-gray-900 mb-6">Add New Topic</h3>
            <form onSubmit={handleCreateTopic}>
              <div className="space-y-4">
                <div>
                  <label className="label">Topic Title *</label>
                  <input
                    type="text"
                    className="input"
                    value={newTopic.title}
                    onChange={(e) => setNewTopic({ ...newTopic, title: e.target.value })}
                    placeholder="e.g., The Future of AI in Healthcare"
                    required
                  />
                </div>

                <div>
                  <label className="label">Description</label>
                  <textarea
                    className="input"
                    rows="4"
                    value={newTopic.description}
                    onChange={(e) => setNewTopic({ ...newTopic, description: e.target.value })}
                    placeholder="Provide additional context for the AI..."
                  />
                </div>

                <div>
                  <label className="label">Keywords (comma-separated)</label>
                  <input
                    type="text"
                    className="input"
                    value={newTopic.keywords}
                    onChange={(e) => setNewTopic({ ...newTopic, keywords: e.target.value })}
                    placeholder="AI, healthcare, machine learning, diagnostics"
                  />
                </div>

                <div>
                  <label className="label">Scheduled Date (optional)</label>
                  <input
                    type="datetime-local"
                    className="input"
                    value={newTopic.scheduled_date}
                    onChange={(e) => setNewTopic({ ...newTopic, scheduled_date: e.target.value })}
                  />
                </div>
              </div>

              <div className="flex justify-end gap-3 mt-6">
                <button
                  type="button"
                  onClick={() => setShowAddModal(false)}
                  className="btn btn-secondary"
                >
                  Cancel
                </button>
                <button type="submit" className="btn btn-primary">
                  Add Topic
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  )
}
