import { useParams, useNavigate } from 'react-router-dom'
import { useQuery, useMutation } from '@tanstack/react-query'
import { datasetAPI } from '@/api/client'
import { LoadingSpinner, Alert } from '@/components/common'
import { Sparkles, ArrowRight } from 'lucide-react'
import { useState } from 'react'

export default function CleanerAgent() {
  const { jobId } = useParams<{ jobId: string }>()
  const navigate = useNavigate()
  const [cleaningStarted, setCleaningStarted] = useState(false)

  const { data: job, isLoading } = useQuery({
    queryKey: ['curation-job', jobId],
    queryFn: () => datasetAPI.getCurationJob(jobId!),
    enabled: !!jobId,
    refetchInterval: cleaningStarted ? 2000 : false,
  })

  const cleanMutation = useMutation({
    mutationFn: () => datasetAPI.cleanDataset(jobId!),
    onSuccess: () => {
      setCleaningStarted(true)
    },
  })

  const handleClean = () => {
    cleanMutation.mutate()
  }

  const handleNext = () => {
    navigate(`/ingest/${jobId}/qa`)
  }

  if (isLoading) {
    return <LoadingSpinner />
  }

  if (!job) {
    return <Alert type="error" message="Job not found" />
  }

  const isCleaningComplete = job.status === 'qa' || job.status === 'completed'
  const isCleaning = job.status === 'cleaning'

  return (
    <div className="max-w-5xl mx-auto space-y-8">
      {/* Header */}
      <div>
        <button
          onClick={() => navigate('/ingest')}
          className="text-sm text-gray-600 dark:text-gray-400 hover:text-primary mb-4 flex items-center gap-1"
        >
          ← Back
        </button>

        <h1 className="text-4xl font-black text-gray-900 dark:text-white mb-2">
          Data Cleaning
        </h1>
        <p className="text-gray-600 dark:text-gray-400">
          AI-powered cleaning agent will normalize, deduplicate, and prepare your dataset
        </p>
      </div>

      {/* Job Info */}
      <div className="card">
        <div className="flex items-center justify-between">
          <div>
            <h3 className="text-lg font-bold mb-1">{job.dataset_name}</h3>
            <p className="text-sm text-gray-600 dark:text-gray-400">Job ID: {job.id}</p>
          </div>
          <span className={`px-3 py-1 rounded-full text-sm font-medium ${
            isCleaningComplete ? 'bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400' :
            isCleaning ? 'bg-blue-100 text-blue-700 dark:bg-blue-900/30 dark:text-blue-400' :
            'bg-gray-100 text-gray-700 dark:bg-gray-800 dark:text-gray-400'
          }`}>
            {job.status.toUpperCase()}
          </span>
        </div>
      </div>

      {/* Cleaning Progress */}
      {isCleaning && (
        <div className="card">
          <div className="flex items-center gap-4 mb-4">
            <div className="animate-spin material-symbols-outlined text-primary text-2xl">
              progress_activity
            </div>
            <div>
              <h3 className="font-bold">Cleaning in Progress...</h3>
              <p className="text-sm text-gray-600 dark:text-gray-400">
                This may take a few minutes
              </p>
            </div>
          </div>
          <div className="w-full h-2 bg-gray-200 dark:bg-gray-700 rounded-full overflow-hidden">
            <div
              className="h-full bg-primary transition-all duration-300 animate-pulse"
              style={{ width: `${job.progress}%` }}
            />
          </div>
        </div>
      )}

      {/* Cleaning Actions */}
      <div className="grid gap-6">
        <div className="card">
          <div className="flex items-start gap-4">
            <div className="flex h-12 w-12 items-center justify-center rounded-lg bg-secondary/10 text-secondary">
              <Sparkles className="h-6 w-6" />
            </div>
            <div className="flex-1">
              <h3 className="text-lg font-bold mb-2">AI-Powered Cleaning</h3>
              <p className="text-gray-600 dark:text-gray-400 mb-4">
                The cleaning agent will automatically:
              </p>
              <ul className="space-y-2 text-sm text-gray-600 dark:text-gray-400">
                <li className="flex items-center gap-2">
                  <span className="material-symbols-outlined text-secondary text-base">check_circle</span>
                  Remove duplicate rows
                </li>
                <li className="flex items-center gap-2">
                  <span className="material-symbols-outlined text-secondary text-base">check_circle</span>
                  Normalize text (lowercase, whitespace, unicode)
                </li>
                <li className="flex items-center gap-2">
                  <span className="material-symbols-outlined text-secondary text-base">check_circle</span>
                  Handle missing values
                </li>
                <li className="flex items-center gap-2">
                  <span className="material-symbols-outlined text-secondary text-base">check_circle</span>
                  Detect and fix anomalies
                </li>
              </ul>
            </div>
          </div>
        </div>

        {cleanMutation.isError && (
          <Alert
            type="error"
            title="Cleaning Failed"
            message={cleanMutation.error?.message || 'Failed to start cleaning'}
          />
        )}

        {isCleaningComplete && (
          <Alert
            type="success"
            title="Cleaning Complete!"
            message="Your dataset has been successfully cleaned and is ready for QA review."
          />
        )}
      </div>

      {/* Action Buttons */}
      <div className="flex gap-3">
        <button
          className="btn-outline"
          onClick={() => navigate('/catalog')}
        >
          Cancel
        </button>
        
        {!isCleaningComplete && !isCleaning && (
          <button
            className="btn-primary flex-1 flex items-center justify-center gap-2"
            onClick={handleClean}
            disabled={cleanMutation.isPending}
          >
            {cleanMutation.isPending ? (
              <>
                <span className="animate-spin material-symbols-outlined">progress_activity</span>
                Starting...
              </>
            ) : (
              <>
                <Sparkles className="h-4 w-4" />
                Start Cleaning
              </>
            )}
          </button>
        )}

        {isCleaningComplete && (
          <button
            className="btn-primary flex-1 flex items-center justify-center gap-2"
            onClick={handleNext}
          >
            Proceed to QA Review
            <ArrowRight className="h-4 w-4" />
          </button>
        )}
      </div>
    </div>
  )
}
