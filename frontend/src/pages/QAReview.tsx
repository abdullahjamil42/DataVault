import { useParams, useNavigate } from 'react-router-dom'
import { useQuery, useMutation } from '@tanstack/react-query'
import { datasetAPI } from '@/api/client'
import { LoadingSpinner, Alert } from '@/components/common'
import { CheckCircle, AlertTriangle, Download } from 'lucide-react'
import { useState } from 'react'

export default function QAReview() {
  const { jobId } = useParams<{ jobId: string }>()
  const navigate = useNavigate()
  const [qaStarted, setQaStarted] = useState(false)

  const { data: job, isLoading } = useQuery({
    queryKey: ['curation-job', jobId],
    queryFn: () => datasetAPI.getCurationJob(jobId!),
    enabled: !!jobId,
    refetchInterval: qaStarted ? 2000 : false,
  })

  const qaMutation = useMutation({
    mutationFn: () => datasetAPI.runQA(jobId!),
    onSuccess: () => {
      setQaStarted(true)
    },
  })

  const exportMutation = useMutation({
    mutationFn: (format: string) => datasetAPI.exportDataset(jobId!, format),
    onSuccess: (blob, format) => {
      const url = window.URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `${job?.dataset_name || 'dataset'}.${format}`
      a.click()
      window.URL.revokeObjectURL(url)
    },
  })

  if (isLoading) {
    return <LoadingSpinner />
  }

  if (!job) {
    return <Alert type="error" message="Job not found" />
  }

  const isComplete = job.status === 'completed'
  const isRunningQA = job.status === 'qa'

  // Mock QA results
  const qaResults = {
    overall_score: 87,
    checks: [
      { name: 'Missing Values', status: 'passed', details: 'Less than 5% missing values' },
      { name: 'Data Distribution', status: 'passed', details: 'Normal distribution detected' },
      { name: 'Outlier Detection', status: 'warning', details: '3% outliers detected' },
      { name: 'Schema Validation', status: 'passed', details: 'All columns valid' },
    ],
  }

  return (
    <div className="max-w-5xl mx-auto space-y-8">
      {/* Header */}
      <div>
        <button
          onClick={() => navigate(`/ingest/${jobId}/clean`)}
          className="text-sm text-gray-600 dark:text-gray-400 hover:text-primary mb-4 flex items-center gap-1"
        >
          ← Back
        </button>

        <h1 className="text-4xl font-black text-gray-900 dark:text-white mb-2">
          Quality Assurance Review
        </h1>
        <p className="text-gray-600 dark:text-gray-400">
          Automated quality checks to ensure your dataset meets standards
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
            isComplete ? 'bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400' :
            isRunningQA ? 'bg-blue-100 text-blue-700 dark:bg-blue-900/30 dark:text-blue-400' :
            'bg-gray-100 text-gray-700 dark:bg-gray-800 dark:text-gray-400'
          }`}>
            {job.status.toUpperCase()}
          </span>
        </div>
      </div>

      {/* QA Running */}
      {isRunningQA && (
        <div className="card">
          <div className="flex items-center gap-4 mb-4">
            <div className="animate-spin material-symbols-outlined text-primary text-2xl">
              progress_activity
            </div>
            <div>
              <h3 className="font-bold">Running Quality Checks...</h3>
              <p className="text-sm text-gray-600 dark:text-gray-400">
                Analyzing your dataset
              </p>
            </div>
          </div>
        </div>
      )}

      {/* QA Results */}
      {(isComplete || isRunningQA) && (
        <div className="space-y-6">
          {/* Overall Score */}
          <div className="card text-center">
            <h3 className="text-sm font-medium text-gray-600 dark:text-gray-400 mb-2">
              Quality Score
            </h3>
            <div className="text-6xl font-black text-primary mb-2">
              {qaResults.overall_score}%
            </div>
            <p className="text-sm text-gray-600 dark:text-gray-400">
              {qaResults.overall_score >= 80 ? 'Excellent' : qaResults.overall_score >= 60 ? 'Good' : 'Needs Improvement'}
            </p>
          </div>

          {/* Check Results */}
          <div className="card">
            <h3 className="text-lg font-bold mb-4">Quality Checks</h3>
            <div className="space-y-4">
              {qaResults.checks.map((check) => (
                <div
                  key={check.name}
                  className="flex items-start gap-3 p-4 rounded-lg bg-gray-50 dark:bg-gray-800/50"
                >
                  {check.status === 'passed' ? (
                    <CheckCircle className="h-5 w-5 text-green-500 flex-shrink-0 mt-0.5" />
                  ) : (
                    <AlertTriangle className="h-5 w-5 text-yellow-500 flex-shrink-0 mt-0.5" />
                  )}
                  <div className="flex-1">
                    <h4 className="font-medium text-gray-900 dark:text-white mb-1">
                      {check.name}
                    </h4>
                    <p className="text-sm text-gray-600 dark:text-gray-400">
                      {check.details}
                    </p>
                  </div>
                  <span className={`text-xs px-2 py-1 rounded-full font-medium ${
                    check.status === 'passed'
                      ? 'bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400'
                      : 'bg-yellow-100 text-yellow-700 dark:bg-yellow-900/30 dark:text-yellow-400'
                  }`}>
                    {check.status.toUpperCase()}
                  </span>
                </div>
              ))}
            </div>
          </div>

          {qaMutation.isError && (
            <Alert
              type="error"
              title="QA Failed"
              message={qaMutation.error?.message || 'Failed to run quality checks'}
            />
          )}

          {isComplete && (
            <Alert
              type="success"
              title="Quality Assurance Complete!"
              message="Your dataset has passed all quality checks and is ready to export."
            />
          )}
        </div>
      )}

      {/* Action Buttons */}
      <div className="flex gap-3">
        <button
          className="btn-outline"
          onClick={() => navigate('/catalog')}
        >
          Back to Catalog
        </button>

        {!isComplete && !isRunningQA && (
          <button
            className="btn-primary flex-1"
            onClick={() => qaMutation.mutate()}
            disabled={qaMutation.isPending}
          >
            {qaMutation.isPending ? 'Starting...' : 'Run QA Checks'}
          </button>
        )}

        {isComplete && (
          <>
            <button
              className="btn-secondary flex items-center gap-2"
              onClick={() => exportMutation.mutate('csv')}
              disabled={exportMutation.isPending}
            >
              <Download className="h-4 w-4" />
              Export CSV
            </button>
            <button
              className="btn-secondary flex items-center gap-2"
              onClick={() => exportMutation.mutate('json')}
              disabled={exportMutation.isPending}
            >
              <Download className="h-4 w-4" />
              Export JSON
            </button>
          </>
        )}
      </div>
    </div>
  )
}
