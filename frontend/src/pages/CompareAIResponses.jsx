import { useState, useEffect } from 'react'
import { toast } from 'react-hot-toast'
import { getTopics, getResponses, createArticle, rateResponse } from '../api/api'
import ReactMarkdown from 'react-markdown'

export default function CompareAIResponses({ onPageChange }) {
  const [topics, setTopics] = useState([])
  const [selectedTopic, setSelectedTopic] = useState(null)
  const [responses, setResponses] = useState([])
  const [selectedResponse, setSelectedResponse] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadGeneratedTopics()
  }, [])

  useEffect(() => {
    if (selectedTopic) {
      loadResponses(selectedTopic.id)
    }
  }, [selectedTopic])

  const loadGeneratedTopics = async () => {
    try {
      const response = await getTopics('generated')
      setTopics(response.data)
      if (response.data.length > 0) {
        setSelectedTopic(response.data[0])
      }
    } catch (error) {
      toast.error('Failed to load topics')
      console.error(error)
    } finally {
      setLoading(false)
    }
  }

  const loadResponses = async (topicId) => {
    try {
      const response = await getResponses(topicId)
      setResponses(response.data)
      if (response.data.length > 0) {
        setSelectedResponse(response.data[0])
      }
    } catch (error) {
      toast.error('Failed to load AI responses')
      console.error(error)
    }
  }

  const handleRating = async (responseId, rating) => {
    try {
      await rateResponse(responseId, rating)
      toast.success('Rating saved!')
      loadResponses(selectedTopic.id)
    } catch (error) {
      toast.error('Failed to save rating')
      console.error(error)
    }
  }

  const handleSelectArticle = async () => {
    if (!selectedResponse) return

    try {
      await createArticle({
        topic_id: selectedTopic.id,
        selected_response_id: selectedResponse.id,
        title: selectedResponse.title || selectedTopic.title,
        edited_content: selectedResponse.content,
        tags: selectedTopic.keywords
      })
      toast.success('Article selected! Edit it in the Articles page.')
      onPageChange('articles')
    } catch (error) {
      toast.error('Failed to select article')
      console.error(error)
    }
  }

  if (loading) {
    return <div className="text-center py-12">Loading...</div>
  }

  if (topics.length === 0) {
    return (
      <div className="card text-center py-12">
        <h3 className="text-lg font-semibold text-gray-900 mb-2">No Generated Content</h3>
        <p className="text-gray-600 mb-4">Generate content for topics first</p>
        <button
          onClick={() => onPageChange('queue')}
          className="btn btn-primary"
        >
          Go to Topics Queue
        </button>
      </div>
    )
  }

  const aiProviderColors = {
    claude: 'bg-purple-100 text-purple-800',
    gemini: 'bg-blue-100 text-blue-800',
    gpt4: 'bg-green-100 text-green-800',
    grok: 'bg-orange-100 text-orange-800'
  }

  const aiProviderNames = {
    claude: 'Claude',
    gemini: 'Gemini',
    gpt4: 'GPT-4',
    grok: 'Grok'
  }

  return (
    <div>
      <div className="mb-6">
        <h2 className="text-3xl font-bold text-gray-900 mb-2">Compare AI Responses</h2>
        <p className="text-gray-600">Review and select the best AI-generated content</p>
      </div>

      {/* Topic Selector */}
      <div className="card mb-6">
        <label className="label">Select Topic</label>
        <select
          className="input"
          value={selectedTopic?.id || ''}
          onChange={(e) => {
            const topic = topics.find(t => t.id === parseInt(e.target.value))
            setSelectedTopic(topic)
          }}
        >
          {topics.map(topic => (
            <option key={topic.id} value={topic.id}>{topic.title}</option>
          ))}
        </select>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
        {/* AI Provider Tabs */}
        <div className="lg:col-span-1">
          <div className="card space-y-2">
            <h3 className="font-semibold text-gray-900 mb-3">AI Providers ({responses.length})</h3>
            {responses.map(response => (
              <button
                key={response.id}
                onClick={() => setSelectedResponse(response)}
                className={`w-full text-left px-4 py-3 rounded-lg transition-colors ${
                  selectedResponse?.id === response.id
                    ? 'bg-primary-50 border-2 border-primary-500'
                    : 'bg-gray-50 hover:bg-gray-100 border-2 border-transparent'
                }`}
              >
                <div className="flex items-center justify-between mb-2">
                  <span className={`badge ${aiProviderColors[response.ai_provider]}`}>
                    {aiProviderNames[response.ai_provider]}
                  </span>
                  {response.rating && (
                    <span className="text-yellow-500 text-sm">
                      ⭐ {response.rating.toFixed(1)}
                    </span>
                  )}
                </div>
                <div className="text-xs text-gray-600">
                  {response.word_count} words
                </div>
              </button>
            ))}
          </div>
        </div>

        {/* Content Preview */}
        <div className="lg:col-span-3">
          {selectedResponse ? (
            <div className="card">
              <div className="flex justify-between items-start mb-6">
                <div>
                  <h3 className="text-2xl font-bold text-gray-900 mb-2">
                    {selectedResponse.title || selectedTopic.title}
                  </h3>
                  <span className={`badge ${aiProviderColors[selectedResponse.ai_provider]}`}>
                    {aiProviderNames[selectedResponse.ai_provider]}
                  </span>
                  <span className="ml-2 text-sm text-gray-600">
                    {selectedResponse.word_count} words
                  </span>
                </div>
                <button
                  onClick={handleSelectArticle}
                  className="btn btn-success"
                >
                  ✅ Select This Article
                </button>
              </div>

              {/* Rating */}
              <div className="mb-6 pb-6 border-b border-gray-200">
                <label className="label">Rate this response</label>
                <div className="flex gap-2">
                  {[1, 2, 3, 4, 5].map(rating => (
                    <button
                      key={rating}
                      onClick={() => handleRating(selectedResponse.id, rating)}
                      className={`px-4 py-2 rounded-lg transition-colors ${
                        selectedResponse.rating && rating <= selectedResponse.rating
                          ? 'bg-yellow-400 text-white'
                          : 'bg-gray-200 text-gray-600 hover:bg-gray-300'
                      }`}
                    >
                      ⭐ {rating}
                    </button>
                  ))}
                </div>
              </div>

              {/* Research Summary */}
              {selectedResponse.research_summary && (
                <div className="mb-6 p-4 bg-blue-50 rounded-lg border border-blue-200">
                  <h4 className="font-semibold text-blue-900 mb-2">📊 Research Summary</h4>
                  <p className="text-blue-800 text-sm">{selectedResponse.research_summary}</p>
                </div>
              )}

              {/* Content */}
              <div className="prose max-w-none">
                <ReactMarkdown>{selectedResponse.content}</ReactMarkdown>
              </div>
            </div>
          ) : (
            <div className="card text-center py-12">
              <p className="text-gray-500">Select an AI provider to view the response</p>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
