import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { datasetAPI } from '@/api/client'
import { DatasetCard, LoadingSpinner, EmptyState, Alert } from '@/components/common'
import { Search, Database, Filter, Upload } from 'lucide-react'
import { useNavigate } from 'react-router-dom'

export default function DatasetCatalog() {
  const navigate = useNavigate()
  const [searchQuery, setSearchQuery] = useState('')
  const [semanticMode, setSemanticMode] = useState(false)
  const [selectedDomain, setSelectedDomain] = useState<string>('')
  const [selectedSource, setSelectedSource] = useState<string>('')

  const { data: datasets, isLoading, error } = useQuery({
    queryKey: ['datasets', searchQuery, selectedDomain, selectedSource, semanticMode],
    queryFn: () => {
      if (semanticMode && searchQuery) {
        return datasetAPI.semanticSearch(searchQuery, 50)
      }
      return datasetAPI.searchDatasets(
        searchQuery || undefined,
        selectedSource || undefined,
        selectedDomain || undefined
      )
    },
    enabled: !semanticMode || (semanticMode && searchQuery.length > 0),
  })

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault()
    // Query will automatically refetch due to queryKey dependency
  }

  return (
    <div className="flex flex-col md:flex-row w-full gap-8">
      {/* Sidebar Filters */}
      <aside className="w-full md:w-64 lg:w-72 flex-shrink-0">
        <div className="sticky top-24 space-y-6">
          <h3 className="text-lg font-bold px-2">Filters</h3>

          {/* Domain Filter */}
          <div>
            <label className="block text-sm font-medium text-gray-600 dark:text-gray-400 mb-2 px-2">
              Domain
            </label>
            <select
              className="input-field"
              value={selectedDomain}
              onChange={(e) => setSelectedDomain(e.target.value)}
            >
              <option value="">All Domains</option>
              <option value="computer_vision">Computer Vision</option>
              <option value="natural_language_processing">Natural Language Processing</option>
              <option value="audio_processing">Audio Processing</option>
              <option value="tabular">Tabular Data</option>
              <option value="time_series">Time Series</option>
              <option value="reinforcement_learning">Reinforcement Learning</option>
            </select>
          </div>

          {/* Source Filter */}
          <div>
            <label className="block text-sm font-medium text-gray-600 dark:text-gray-400 mb-2 px-2">
              Source
            </label>
            <select
              className="input-field"
              value={selectedSource}
              onChange={(e) => setSelectedSource(e.target.value)}
            >
              <option value="">All Sources</option>
              <option value="kaggle">Kaggle</option>
              <option value="github">GitHub</option>
              <option value="huggingface">HuggingFace</option>
            </select>
          </div>

          {/* Search Mode */}
          <div>
            <label className="block text-sm font-medium text-gray-600 dark:text-gray-400 mb-2 px-2">
              Search Mode
            </label>
            <div className="flex items-center gap-2 rounded-lg bg-gray-100 dark:bg-gray-800 p-1">
              <button
                className={`flex-1 text-sm py-2 rounded-md transition-colors ${
                  !semanticMode
                    ? 'bg-primary text-white'
                    : 'text-gray-600 dark:text-gray-400 hover:bg-gray-200 dark:hover:bg-gray-700'
                }`}
                onClick={() => setSemanticMode(false)}
              >
                Keyword
              </button>
              <button
                className={`flex-1 text-sm py-2 rounded-md transition-colors ${
                  semanticMode
                    ? 'bg-primary text-white'
                    : 'text-gray-600 dark:text-gray-400 hover:bg-gray-200 dark:hover:bg-gray-700'
                }`}
                onClick={() => setSemanticMode(true)}
              >
                Semantic
              </button>
            </div>
            {semanticMode && (
              <p className="text-xs text-gray-500 dark:text-gray-400 mt-2 px-2">
                AI-powered search finds datasets by meaning, not just keywords
              </p>
            )}
          </div>

          {/* Clear Filters */}
          <button
            className="w-full btn-outline"
            onClick={() => {
              setSearchQuery('')
              setSelectedDomain('')
              setSelectedSource('')
              setSemanticMode(false)
            }}
          >
            Clear All Filters
          </button>
        </div>
      </aside>

      {/* Main Content */}
      <div className="flex-1 min-w-0">
        {/* Search Bar */}
        <form onSubmit={handleSearch} className="mb-6">
          <div className="relative">
            <Search className="absolute left-4 top-1/2 -translate-y-1/2 h-5 w-5 text-gray-400" />
            <input
              type="text"
              placeholder={semanticMode ? "Describe what you're looking for..." : "Search datasets..."}
              className="input-field pl-12 pr-4 py-3 text-lg"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
            />
            {semanticMode && (
              <span className="absolute right-4 top-1/2 -translate-y-1/2 text-xs bg-secondary text-white px-2 py-1 rounded">
                AI
              </span>
            )}
          </div>
        </form>

        {/* Results Header */}
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-xl font-bold text-gray-900 dark:text-white">
            {isLoading ? 'Loading...' : `${datasets?.length || 0} Datasets Found`}
          </h2>
          <button className="btn-outline flex items-center gap-2 text-sm">
            <Filter className="h-4 w-4" />
            Sort
          </button>
        </div>

        {/* Error State */}
        {error && (
          <Alert
            type="error"
            title="Search Failed"
            message="Unable to fetch datasets. Please check your connection and try again."
          />
        )}

        {/* Loading State */}
        {isLoading && <LoadingSpinner />}

        {/* Empty State */}
        {!isLoading && datasets && datasets.length === 0 && (
          <EmptyState
            icon={<Database className="h-12 w-12" />}
            title="No Datasets Found"
            description="Try adjusting your filters or search query to find what you're looking for."
            action={
              <button
                className="btn-primary"
                onClick={() => {
                  setSearchQuery('')
                  setSelectedDomain('')
                  setSelectedSource('')
                }}
              >
                Clear Filters
              </button>
            }
          />
        )}

        {/* Results Grid */}
        {datasets && datasets.length > 0 && (
          <div className="space-y-4">
            <div className="flex items-center justify-between mb-6">
              <p className="text-sm text-gray-600 dark:text-gray-400">
                Found <span className="font-semibold text-primary">{datasets.length}</span> datasets
              </p>
              <button
                type="button"
                className="btn-primary flex items-center gap-2"
                onClick={() => navigate('/ingest')}
              >
                <Upload className="w-4 h-4" />
                Create Dataset
              </button>
            </div>
            <div className="grid grid-cols-1 gap-6">
              {datasets.map((dataset: any) => (
                <div
                  key={dataset.id}
                  className="card hover:shadow-xl transition-all p-6"
                >
                  <div className="flex items-start justify-between gap-4">
                    <div className="flex-1 min-w-0 cursor-pointer" onClick={() => navigate(`/catalog/${dataset.id}`)}>
                      <h3 className="text-xl font-bold text-primary mb-2">{dataset.name}</h3>
                      <p className="text-gray-600 dark:text-gray-400 mb-4">
                        {dataset.description || 'No description available'}
                      </p>
                      <div className="flex flex-wrap gap-2 mb-4">
                        {dataset.tags?.slice(0, 5).map((tag: string, idx: number) => (
                          <span
                            key={idx}
                            className="px-3 py-1 text-xs font-medium rounded-full bg-gray-100 dark:bg-gray-800 text-gray-700 dark:text-gray-300"
                          >
                            {tag}
                          </span>
                        ))}
                      </div>
                      <div className="flex items-center gap-6 text-sm text-gray-500 dark:text-gray-400">
                        <div className="flex items-center gap-1">
                          <Database className="w-4 h-4" />
                          <span className="capitalize">{dataset.source}</span>
                        </div>
                        {dataset.domain && (
                          <div className="capitalize">
                            {dataset.domain.replace(/_/g, ' ')}
                          </div>
                        )}
                        {dataset.download_count && (
                          <div>{dataset.download_count.toLocaleString()} downloads</div>
                        )}
                      </div>
                    </div>
                    <div className="flex flex-col items-end gap-2">
                      {dataset.trend_score && (
                        <div className="px-3 py-1 rounded-lg bg-green-100 dark:bg-green-900/30 text-green-700 dark:text-green-400 text-sm font-bold">
                          {dataset.trend_score.toFixed(1)}% Trending
                        </div>
                      )}
                      {dataset.quality_score && (
                        <div className="text-sm text-gray-500 dark:text-gray-400">
                          Quality: {dataset.quality_score.toFixed(1)}%
                        </div>
                      )}
                    </div>
                  </div>
                  <div className="flex gap-2 mt-4 pt-4 border-t border-gray-200 dark:border-gray-700">
                    <button
                      onClick={(e) => {
                        e.stopPropagation();
                        alert('Data Cleaning: Remove duplicates, handle missing values, fix outliers');
                      }}
                      className="btn-secondary text-sm flex items-center gap-1.5"
                    >
                      <span className="material-symbols-outlined text-base">cleaning_services</span>
                      Clean
                    </button>
                    <button
                      onClick={(e) => {
                        e.stopPropagation();
                        alert('Label Management: Add, update, or remove dataset labels');
                      }}
                      className="btn-secondary text-sm flex items-center gap-1.5"
                    >
                      <span className="material-symbols-outlined text-base">label</span>
                      Labels
                    </button>
                    <button
                      onClick={(e) => {
                        e.stopPropagation();
                        navigate(`/catalog/${dataset.id}`);
                      }}
                      className="btn-primary text-sm flex items-center gap-1.5 ml-auto"
                    >
                      View Details
                    </button>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
