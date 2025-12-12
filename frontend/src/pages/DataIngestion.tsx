import { useState } from 'react'
import { useMutation } from '@tanstack/react-query'
import { datasetAPI } from '@/api/client'
import { Alert } from '@/components/common'
import { Upload, FileText, Link as LinkIcon, CheckCircle } from 'lucide-react'
import { useNavigate } from 'react-router-dom'

export default function DataIngestion() {
  const navigate = useNavigate()
  const [step, setStep] = useState(1)
  const [datasetName, setDatasetName] = useState('')
  const [sourceUrl, setSourceUrl] = useState('')
  const [sourceType, setSourceType] = useState<'url' | 'pdf' | 'csv' | 'json'>('url')
  const [file, setFile] = useState<File | null>(null)

  const [jobId, setJobId] = useState<string | null>(null)
  const [jobStatus, setJobStatus] = useState<any>(null)

  const ingestMutation = useMutation({
    mutationFn: (data: { datasetName: string; sourceUrl: string; sourceType: string }) =>
      datasetAPI.ingestDataset(data.datasetName, data.sourceUrl, data.sourceType),
    onSuccess: (data) => {
      setJobId(data.job_id)
      setStep(2)
      pollJobStatus(data.job_id)
    },
  })

  const cleanMutation = useMutation({
    mutationFn: (jobId: string) => datasetAPI.cleanDataset(jobId),
    onSuccess: () => {
      setStep(3)
    },
  })

  const qaMutation = useMutation({
    mutationFn: (jobId: string) => datasetAPI.runQA(jobId),
    onSuccess: () => {
      setStep(4)
      setTimeout(() => navigate('/catalog'), 2000)
    },
  })

  const pollJobStatus = async (jobId: string) => {
    const checkStatus = async () => {
      try {
        const status = await datasetAPI.getCurationJob(jobId)
        setJobStatus(status)
        if (status.status === 'completed' || status.status === 'failed') {
          return
        }
        setTimeout(checkStatus, 2000)
      } catch (error) {
        console.error('Failed to check job status:', error)
      }
    }
    checkStatus()
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    
    if (step === 1 && datasetName && sourceUrl) {
      ingestMutation.mutate({
        datasetName,
        sourceUrl,
        sourceType,
      })
    }
  }

  const handleNextStep = () => {
    if (step === 2 && jobId) {
      cleanMutation.mutate(jobId)
    } else if (step === 3 && jobId) {
      qaMutation.mutate(jobId)
    }
  }

  const progressPercentage = (step / 4) * 100

  return (
    <div className="max-w-5xl mx-auto space-y-8">
      {/* Header */}
      <div>
        <h1 className="text-4xl font-black text-gray-900 dark:text-white mb-2">
          Create New Dataset
        </h1>
        <p className="text-gray-600 dark:text-gray-400">
          Follow the steps below to upload, clean, and prepare your data for use.
        </p>
      </div>

      {/* Progress Bar */}
      <div className="space-y-2">
        <div className="flex justify-between text-sm font-medium text-gray-700 dark:text-gray-300">
          <span>Step {step} of 4</span>
          <span>{Math.round(progressPercentage)}%</span>
        </div>
        <div className="w-full h-2 bg-gray-200 dark:bg-gray-700 rounded-full overflow-hidden">
          <div
            className="h-full bg-primary transition-all duration-300"
            style={{ width: `${progressPercentage}%` }}
          />
        </div>
      </div>

      {/* Step Tabs */}
      <div className="border-b border-gray-200 dark:border-gray-700">
        <div className="flex">
          {['Upload', 'Preview', 'Cleaning', 'Complete'].map((label, index) => (
            <button
              key={label}
              className={`flex-1 pb-3 text-sm font-bold transition-colors ${
                step === index + 1
                  ? 'text-primary border-b-3 border-primary'
                  : 'text-gray-500 dark:text-gray-400'
              }`}
              onClick={() => step > index + 1 && setStep(index + 1)}
              disabled={step <= index}
            >
              {index + 1}. {label}
            </button>
          ))}
        </div>
      </div>

      {/* Step Content */}
      <form onSubmit={handleSubmit} className="space-y-6">
        {step === 1 && (
          <>
            <div className="card">
              <h2 className="text-xl font-bold mb-4">Dataset Information</h2>
              
              <div className="space-y-4">
                <div>
                  <label className="block text-sm font-medium mb-2">Dataset Name</label>
                  <input
                    type="text"
                    placeholder="Enter a descriptive name"
                    className="input-field"
                    value={datasetName}
                    onChange={(e) => setDatasetName(e.target.value)}
                    required
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium mb-2">Source Type</label>
                  <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
                    {[
                      { value: 'url', label: 'URL', icon: LinkIcon },
                      { value: 'pdf', label: 'PDF', icon: FileText },
                      { value: 'csv', label: 'CSV', icon: FileText },
                      { value: 'json', label: 'JSON', icon: FileText },
                    ].map(({ value, label, icon: Icon }) => (
                      <button
                        key={value}
                        type="button"
                        className={`flex flex-col items-center gap-2 p-4 rounded-lg border-2 transition-colors ${
                          sourceType === value
                            ? 'border-primary bg-primary/5'
                            : 'border-gray-200 dark:border-gray-700 hover:border-primary/50'
                        }`}
                        onClick={() => setSourceType(value as any)}
                      >
                        <Icon className="h-6 w-6" />
                        <span className="text-sm font-medium">{label}</span>
                      </button>
                    ))}
                  </div>
                </div>

                <div>
                  <label className="block text-sm font-medium mb-2">Source URL</label>
                  <input
                    type="url"
                    placeholder="https://example.com/dataset"
                    className="input-field"
                    value={sourceUrl}
                    onChange={(e) => setSourceUrl(e.target.value)}
                    required
                  />
                  <p className="text-xs text-gray-500 mt-1">
                    Supports Kaggle, GitHub, HuggingFace, and direct file URLs
                  </p>
                </div>
              </div>
            </div>

            {ingestMutation.isError && (
              <Alert
                type="error"
                title="Ingestion Failed"
                message={ingestMutation.error?.message || 'Failed to start ingestion. Please try again.'}
              />
            )}

            <div className="flex justify-end gap-3">
              <button
                type="button"
                className="btn-secondary"
                onClick={() => navigate('/catalog')}
              >
                Cancel
              </button>
              <button
                type="submit"
                className="btn-primary px-8"
                disabled={!datasetName || !sourceUrl || ingestMutation.isPending}
              >
                {ingestMutation.isPending ? 'Processing...' : 'Start Ingestion →'}
              </button>
            </div>
          </>
        )}

        {step === 2 && (
          <div className="card">
            <h2 className="text-xl font-bold mb-4">Data Preview</h2>
            {jobStatus && (
              <div className="space-y-4">
                <div className="bg-gray-50 dark:bg-gray-800 p-4 rounded-lg">
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-sm font-medium">Status:</span>
                    <span className="px-3 py-1 rounded-full text-sm font-medium bg-blue-100 text-blue-700">
                      {jobStatus.status}
                    </span>
                  </div>
                  <div className="flex items-center justify-between">
                    <span className="text-sm font-medium">Progress:</span>
                    <span className="text-sm">{jobStatus.progress}%</span>
                  </div>
                  <div className="w-full h-2 bg-gray-200 rounded-full mt-2">
                    <div className="h-full bg-primary rounded-full transition-all" style={{ width: `${jobStatus.progress}%` }} />
                  </div>
                </div>
                <p className="text-sm text-gray-600 dark:text-gray-400">
                  Dataset ingested successfully. Review the data and proceed to cleaning.
                </p>
                <div className="flex justify-end gap-3 pt-4">
                  <button type="button" className="btn-secondary" onClick={() => navigate('/catalog')}>
                    Cancel
                  </button>
                  <button
                    type="button"
                    className="btn-primary px-8"
                    onClick={handleNextStep}
                    disabled={cleanMutation.isPending}
                  >
                    {cleanMutation.isPending ? 'Cleaning...' : 'Clean Data →'}
                  </button>
                </div>
              </div>
            )}
          </div>
        )}

        {step === 3 && (
          <div className="card">
            <h2 className="text-xl font-bold mb-4">Data Cleaning</h2>
            <div className="space-y-4">
              <div className="bg-green-50 dark:bg-green-900/20 p-4 rounded-lg">
                <p className="text-sm text-green-700 dark:text-green-400">
                  ✓ Data cleaned successfully
                </p>
              </div>
              <div className="flex justify-end gap-3 pt-4">
                <button type="button" className="btn-secondary" onClick={() => navigate('/catalog')}>
                  Cancel
                </button>
                <button
                  type="button"
                  className="btn-primary px-8"
                  onClick={handleNextStep}
                  disabled={qaMutation.isPending}
                >
                  {qaMutation.isPending ? 'Running QA...' : 'Run Quality Check →'}
                </button>
              </div>
            </div>
          </div>
        )}

        {step === 4 && (
          <div className="card text-center py-12">
            <CheckCircle className="w-20 h-20 text-green-500 mx-auto mb-4" />
            <h3 className="text-2xl font-bold mb-2">Dataset Created Successfully!</h3>
            <p className="text-gray-600 dark:text-gray-400 mb-2">
              Your dataset has been ingested and added to the catalog.
            </p>
            {jobStatus?.dataset_name && (
              <div className="bg-green-50 dark:bg-green-900/20 border border-green-200 dark:border-green-800 rounded-lg p-4 max-w-md mx-auto my-4">
                <p className="text-sm text-green-800 dark:text-green-200">
                  <strong>Dataset:</strong> {jobStatus.dataset_name}
                </p>
              </div>
            )}
            <div className="flex gap-3 justify-center mt-6">
              <button
                type="button"
                className="btn-primary px-8"
                onClick={() => navigate('/catalog')}
              >
                View in Catalog
              </button>
              <button
                type="button"
                className="btn-secondary px-8"
                onClick={() => window.location.reload()}
              >
                Create Another
              </button>
            </div>
          </div>
        )}
      </form>
    </div>
  )
}
