import { useParams, useNavigate } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { datasetAPI } from '@/api/client'
import { LoadingSpinner, Alert, DatasetCard } from '@/components/common'
import { ExternalLink, Download, Star, TrendingUp, Calendar } from 'lucide-react'
import { format } from 'date-fns'

export default function DatasetDetails() {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()

  const { data: dataset, isLoading, error } = useQuery({
    queryKey: ['dataset', id],
    queryFn: () => datasetAPI.getDatasetById(id!),
    enabled: !!id,
  })

  const { data: similarDatasets } = useQuery({
    queryKey: ['similar-datasets', id],
    queryFn: () => datasetAPI.getSimilarDatasets(id!, 4),
    enabled: !!id,
  })

  if (isLoading) {
    return <LoadingSpinner />
  }

  if (error || !dataset) {
    return (
      <Alert
        type="error"
        title="Dataset Not Found"
        message="The requested dataset could not be loaded."
      />
    )
  }

  return (
    <div className="max-w-5xl mx-auto space-y-8">
      {/* Header */}
      <div>
        <button
          onClick={() => navigate('/catalog')}
          className="text-sm text-gray-600 dark:text-gray-400 hover:text-primary mb-4 flex items-center gap-1"
        >
          ← Back to Catalog
        </button>

        <div className="flex items-start justify-between gap-4">
          <div className="flex-1">
            <h1 className="text-4xl font-black text-gray-900 dark:text-white mb-2">
              {dataset.name}
            </h1>
            <div className="flex items-center gap-3 text-gray-600 dark:text-gray-400">
              <span className="capitalize font-medium">{dataset.source}</span>
              {dataset.domain && (
                <>
                  <span>•</span>
                  <span>{dataset.domain}</span>
                </>
              )}
              {dataset.last_updated && (
                <>
                  <span>•</span>
                  <span className="flex items-center gap-1">
                    <Calendar className="h-4 w-4" />
                    Updated {format(new Date(dataset.last_updated), 'MMM d, yyyy')}
                  </span>
                </>
              )}
            </div>
          </div>

          <div className="flex gap-2">
            <button
              onClick={() => alert('Data Cleaning feature - Clean missing values, duplicates, and outliers')}
              className="btn-secondary flex items-center gap-2"
            >
              <span className="material-symbols-outlined text-base">cleaning_services</span>
              Clean Data
            </button>
            <button
              onClick={() => alert('Label Management feature - Update, add, or modify dataset labels')}
              className="btn-secondary flex items-center gap-2"
            >
              <span className="material-symbols-outlined text-base">label</span>
              Update Labels
            </button>
            {dataset.url && (
              <a
                href={dataset.url}
                target="_blank"
                rel="noopener noreferrer"
                className="btn-primary flex items-center gap-2"
              >
                <ExternalLink className="h-4 w-4" />
                View Source
              </a>
            )}
          </div>
        </div>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
        {dataset.downloads !== undefined && (
          <div className="card text-center">
            <Download className="h-6 w-6 mx-auto mb-2 text-primary" />
            <p className="text-2xl font-bold text-gray-900 dark:text-white">
              {dataset.downloads.toLocaleString()}
            </p>
            <p className="text-sm text-gray-600 dark:text-gray-400">Downloads</p>
          </div>
        )}
        
        {dataset.stars !== undefined && (
          <div className="card text-center">
            <Star className="h-6 w-6 mx-auto mb-2 text-accent" />
            <p className="text-2xl font-bold text-gray-900 dark:text-white">
              {dataset.stars.toLocaleString()}
            </p>
            <p className="text-sm text-gray-600 dark:text-gray-400">Stars</p>
          </div>
        )}

        {dataset.trend_score !== undefined && (
          <div className="card text-center">
            <TrendingUp className="h-6 w-6 mx-auto mb-2 text-secondary" />
            <p className="text-2xl font-bold text-gray-900 dark:text-white">
              {Math.round(dataset.trend_score)}
            </p>
            <p className="text-sm text-gray-600 dark:text-gray-400">Trend Score</p>
          </div>
        )}

        {dataset.quality_score !== undefined && (
          <div className="card text-center">
            <span className="material-symbols-outlined text-3xl mx-auto mb-2 text-green-500">
              verified
            </span>
            <p className="text-2xl font-bold text-gray-900 dark:text-white">
              {Math.round(dataset.quality_score)}%
            </p>
            <p className="text-sm text-gray-600 dark:text-gray-400">Quality</p>
          </div>
        )}
      </div>

      {/* Description */}
      <div className="card">
        <h2 className="text-xl font-bold mb-4">Description</h2>
        <p className="text-gray-700 dark:text-gray-300 leading-relaxed">
          {dataset.description || 'No description available.'}
        </p>
      </div>

      {/* Tags */}
      {dataset.tags && dataset.tags.length > 0 && (
        <div className="card">
          <h2 className="text-xl font-bold mb-4">Tags</h2>
          <div className="flex flex-wrap gap-2">
            {dataset.tags.map((tag) => (
              <span
                key={tag}
                className="px-3 py-1.5 bg-primary/10 text-primary rounded-lg text-sm font-medium"
              >
                {tag}
              </span>
            ))}
          </div>
        </div>
      )}

      {/* Similar Datasets */}
      {similarDatasets && similarDatasets.length > 0 && (
        <div>
          <h2 className="text-2xl font-bold mb-4">Similar Datasets</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {similarDatasets.map((similar) => (
              <DatasetCard
                key={similar.dataset_id}
                dataset={{
                  id: similar.dataset_id,
                  name: similar.name,
                  source: similar.source,
                  domain: similar.domain,
                  description: similar.text,
                }}
                onClick={() => navigate(`/catalog/${similar.dataset_id}`)}
              />
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
