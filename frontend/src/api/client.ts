import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

export const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Types
export interface Dataset {
  id: string
  name: string
  source: string
  source_url: string
  description?: string
  domain?: string
  tags?: string[]
  trend_score?: number
  quality_score?: number
  download_count?: number
  star_count?: number
  updated_at?: string
  created_at?: string
}

export interface TrendReport {
  id: string
  report_type: string
  top_datasets: any[]
  created_at: string
}

export interface CurationJob {
  job_id: string
  dataset_name?: string
  source_path: string
  source_type: string
  status: 'pending' | 'running' | 'cleaning' | 'qa' | 'exporting' | 'completed' | 'failed' | 'cancelled'
  progress: number
  current_stage?: string
  error_message?: string
  created_at: string
  completed_at?: string
}

export interface SemanticSearchResult {
  dataset_id: string
  name: string
  source: string
  domain: string
  similarity_score: number
  text: string
}

export interface ChatMessage {
  message: string
}

export interface ChatResponse {
  response: string
  sources: string[]
}

// API Functions
export const datasetAPI = {
  // Trends
  getTrendingDatasets: async (limit = 50, days = 30) => {
    const { data } = await api.get<Dataset[]>('/api/v1/trends/datasets', {
      params: { limit, days },
    })
    return data
  },

  getDatasetById: async (id: string) => {
    const { data } = await api.get<Dataset>(`/api/v1/trends/datasets/${id}`)
    return data
  },

  analyzeTrends: async () => {
    const { data } = await api.post('/api/v1/trends/analyze')
    return data
  },

  getLatestTrendReport: async (reportType = 'weekly') => {
    const { data } = await api.get<TrendReport>('/api/v1/trends/reports/latest', {
      params: { report_type: reportType },
    })
    return data
  },

  // Catalog
  searchDatasets: async (query?: string, source?: string, domain?: string, limit = 50) => {
    const { data } = await api.get<Dataset[]>('/api/v1/catalog/datasets', {
      params: { query, source, domain, limit },
    })
    return data
  },

  semanticSearch: async (query: string, limit = 10) => {
    const { data } = await api.post<SemanticSearchResult[]>(
      '/api/v1/catalog/search/semantic',
      { query, limit }
    )
    return data
  },

  getSimilarDatasets: async (id: string, n_results = 5) => {
    const { data } = await api.get<SemanticSearchResult[]>(
      `/api/v1/catalog/similar/${id}`,
      { params: { n_results } }
    )
    return data
  },

  // Curation
  ingestDataset: async (datasetName: string, sourceUrl: string, sourceType: string) => {
    const { data } = await api.post<CurationJob>('/api/v1/curate/ingest', {
      source_type: sourceType,
      source_path: sourceUrl,
      user_id: null,
    })
    return data
  },

  getCurationJob: async (jobId: string) => {
    const { data } = await api.get<CurationJob>(`/api/v1/curate/jobs/${jobId}`)
    return data
  },

  listCurationJobs: async (limit = 50) => {
    const { data } = await api.get<CurationJob[]>('/api/v1/curate/jobs', {
      params: { limit },
    })
    return data
  },

  cleanDataset: async (jobId: string) => {
    const { data } = await api.post(`/api/v1/curate/clean/${jobId}`)
    return data
  },

  runQA: async (jobId: string) => {
    const { data } = await api.post(`/api/v1/curate/qa/${jobId}`)
    return data
  },

  exportDataset: async (jobId: string, format = 'csv') => {
    const { data } = await api.get(`/api/v1/curate/export/${jobId}`, {
      params: { format },
    })
    return data
  },

  // Chat
  chat: async (message: string) => {
    const { data } = await api.post<ChatResponse>('/api/v1/chat', { message })
    return data
  },

  // Health
  checkHealth: async () => {
    const { data } = await api.get('/health')
    return data
  },
}
