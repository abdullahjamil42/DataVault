import { useQuery } from '@tanstack/react-query';
import { datasetAPI } from '../api/client';
import { Clock, CheckCircle, XCircle, AlertCircle, Download, RefreshCw, Play, Pause } from 'lucide-react';
import { LoadingSpinner, EmptyState } from '../components/common';
import { format } from 'date-fns';

export default function CurationHistory() {
  const { data: jobs, isLoading, refetch } = useQuery({
    queryKey: ['curationJobs'],
    queryFn: () => datasetAPI.listCurationJobs(50),
    refetchInterval: 5000, // Auto-refresh every 5 seconds
  });

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'completed':
        return <CheckCircle className="w-5 h-5 text-green-500" />;
      case 'cleaning':
      case 'in_progress':
        return <RefreshCw className="w-5 h-5 text-blue-500 animate-spin" />;
      case 'failed':
        return <XCircle className="w-5 h-5 text-red-500" />;
      case 'pending':
        return <Clock className="w-5 h-5 text-yellow-500" />;
      default:
        return <AlertCircle className="w-5 h-5 text-gray-500" />;
    }
  };

  const getStepStatus = (step: string) => {
    switch (step) {
      case 'completed':
        return <CheckCircle className="w-4 h-4 text-green-500" />;
      case 'in_progress':
        return <RefreshCw className="w-4 h-4 text-blue-500 animate-spin" />;
      case 'failed':
        return <XCircle className="w-4 h-4 text-red-500" />;
      default:
        return <Clock className="w-4 h-4 text-gray-400" />;
    }
  };

  if (isLoading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <LoadingSpinner size="lg" />
      </div>
    );
  }

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-primary">Curation History</h1>
          <p className="text-secondary mt-1">Track all dataset processing and curation jobs</p>
        </div>
        <div className="flex gap-3">
          <button className="btn-secondary">
            <Download className="w-4 h-4 mr-2" />
            Export History
          </button>
        </div>
      </div>

      {/* Stats Summary */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="card">
          <div className="text-sm text-secondary mb-1">Total Jobs</div>
          <div className="text-2xl font-bold text-primary">{jobs?.length || 0}</div>
        </div>
        <div className="card">
          <div className="text-sm text-secondary mb-1">Completed</div>
          <div className="text-2xl font-bold text-green-600">
            {jobs?.filter((j: any) => j.status === 'completed').length || 0}
          </div>
        </div>
        <div className="card">
          <div className="text-sm text-secondary mb-1">In Progress</div>
          <div className="text-2xl font-bold text-blue-600">
            {jobs?.filter((j: any) => j.status === 'cleaning' || j.status === 'in_progress').length || 0}
          </div>
        </div>
        <div className="card">
          <div className="text-sm text-secondary mb-1">Failed</div>
          <div className="text-2xl font-bold text-red-600">
            {jobs?.filter((j: any) => j.status === 'failed').length || 0}
          </div>
        </div>
      </div>

      {/* Jobs List */}
      <div className="space-y-4">
        {jobs && jobs.length > 0 ? (
          jobs.map((job: any) => (
            <div key={job.id} className="card hover:shadow-lg transition-shadow">
              <div className="flex items-start justify-between">
                <div className="flex items-start gap-4 flex-1">
                  {getStatusIcon(job.status)}
                  <div className="flex-1">
                    <h3 className="text-lg font-semibold text-primary">{job.dataset_name}</h3>
                    <div className="flex items-center gap-4 mt-2 text-sm text-secondary">
                      <span>Job ID: {job.id}</span>
                      <span>Started: {format(new Date(job.created_at), 'MMM dd, yyyy HH:mm')}</span>
                      {job.completed_at && (
                        <span>Completed: {format(new Date(job.completed_at), 'MMM dd, yyyy HH:mm')}</span>
                      )}
                    </div>

                    {/* Pipeline Steps */}
                    <div className="flex items-center gap-6 mt-4">
                      <div className="flex items-center gap-2">
                        {getStepStatus(job.steps.ingest)}
                        <span className="text-sm text-secondary">Ingest</span>
                      </div>
                      <div className="w-8 h-px bg-gray-300" />
                      <div className="flex items-center gap-2">
                        {getStepStatus(job.steps.clean)}
                        <span className="text-sm text-secondary">Clean</span>
                      </div>
                      <div className="w-8 h-px bg-gray-300" />
                      <div className="flex items-center gap-2">
                        {getStepStatus(job.steps.qa)}
                        <span className="text-sm text-secondary">QA</span>
                      </div>
                    </div>

                    {/* Quality Score */}
                    {job.quality_score && (
                      <div className="mt-3">
                        <div className="flex items-center gap-2">
                          <span className="text-sm text-secondary">Quality Score:</span>
                          <div className="flex items-center gap-2">
                            <div className="w-32 bg-gray-200 rounded-full h-2">
                              <div
                                className="bg-green-500 h-2 rounded-full"
                                style={{ width: `${job.quality_score}%` }}
                              />
                            </div>
                            <span className="text-sm font-semibold text-green-600">{job.quality_score}%</span>
                          </div>
                        </div>
                      </div>
                    )}

                    {/* Error Message */}
                    {job.error && (
                      <div className="mt-3 p-3 bg-red-50 border border-red-200 rounded-lg">
                        <div className="flex items-start gap-2">
                          <AlertCircle className="w-4 h-4 text-red-500 mt-0.5" />
                          <div>
                            <div className="text-sm font-medium text-red-700">Error</div>
                            <div className="text-sm text-red-600 mt-1">{job.error}</div>
                          </div>
                        </div>
                      </div>
                    )}
                  </div>
                </div>

                {/* Actions */}
                <div className="flex gap-2">
                  {job.status === 'completed' && (
                    <button className="btn-secondary text-sm">
                      <Download className="w-4 h-4" />
                    </button>
                  )}
                  {job.status === 'failed' && (
                    <button className="btn-secondary text-sm">
                      <RefreshCw className="w-4 h-4" />
                    </button>
                  )}
                  {(job.status === 'cleaning' || job.status === 'in_progress') && (
                    <button className="btn-secondary text-sm">
                      <Pause className="w-4 h-4" />
                    </button>
                  )}
                </div>
              </div>
            </div>
          ))
        ) : (
          <EmptyState
            icon={Clock}
            title="No Curation Jobs Yet"
            description="Start ingesting and curating datasets to see them here"
            action={{
              label: 'Ingest Dataset',
              onClick: () => window.location.href = '/ingest',
            }}
          />
        )}
      </div>
    </div>
  );
}
