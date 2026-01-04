import { useState, useEffect } from 'react'
import { Toaster, toast } from 'react-hot-toast'
import Dashboard from './pages/Dashboard'
import TopicsQueue from './pages/TopicsQueue'
import CompareAIResponses from './pages/CompareAIResponses'
import Articles from './pages/Articles'
import Publications from './pages/Publications'

function App() {
  const [currentPage, setCurrentPage] = useState('dashboard')
  const [stats, setStats] = useState(null)

  const pages = {
    dashboard: { name: 'Dashboard', icon: '📊', component: Dashboard },
    queue: { name: 'Topics Queue', icon: '📝', component: TopicsQueue },
    compare: { name: 'Compare AI', icon: '🤖', component: CompareAIResponses },
    articles: { name: 'Articles', icon: '📄', component: Articles },
    publications: { name: 'Publications', icon: '🚀', component: Publications },
  }

  const CurrentPageComponent = pages[currentPage].component

  return (
    <div className="min-h-screen bg-gray-50">
      <Toaster position="top-right" />
      
      {/* Header */}
      <header className="bg-white border-b border-gray-200 sticky top-0 z-10">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center">
              <h1 className="text-2xl font-bold text-gray-900">
                🤖 AI Blog Automation
              </h1>
            </div>
            <div className="flex items-center space-x-4">
              <div className="text-sm text-gray-600">
                Auto-posting to <span className="font-semibold">Blogger</span> & <span className="font-semibold">Medium</span>
              </div>
            </div>
          </div>
        </div>
      </header>

      <div className="flex">
        {/* Sidebar Navigation */}
        <aside className="w-64 bg-white border-r border-gray-200 min-h-screen sticky top-16">
          <nav className="p-4 space-y-1">
            {Object.entries(pages).map(([key, page]) => (
              <button
                key={key}
                onClick={() => setCurrentPage(key)}
                className={`w-full flex items-center px-4 py-3 text-left rounded-lg transition-colors ${
                  currentPage === key
                    ? 'bg-primary-50 text-primary-700 font-medium'
                    : 'text-gray-700 hover:bg-gray-50'
                }`}
              >
                <span className="text-xl mr-3">{page.icon}</span>
                <span>{page.name}</span>
              </button>
            ))}
          </nav>
        </aside>

        {/* Main Content */}
        <main className="flex-1 p-8">
          <div className="max-w-7xl mx-auto">
            <CurrentPageComponent onPageChange={setCurrentPage} />
          </div>
        </main>
      </div>
    </div>
  )
}

export default App
