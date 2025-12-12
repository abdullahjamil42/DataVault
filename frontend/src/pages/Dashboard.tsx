import { useQuery } from '@tanstack/react-query'
import { datasetAPI } from '@/api/client'
import { StatCard, DatasetCard, LoadingSpinner, Alert } from '@/components/common'
import { TrendingUp, Database, Upload, Activity } from 'lucide-react'
import { useNavigate } from 'react-router-dom'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, LineChart, Line } from 'recharts'

export default function Dashboard() {
  const navigate = useNavigate()

  const { data: trendingDatasets, isLoading, error } = useQuery({
    queryKey: ['trending-datasets'],
    queryFn: () => datasetAPI.getTrendingDatasets(10, 30),
  })

  const { data: trendReport } = useQuery({
    queryKey: ['trend-report'],
    queryFn: () => datasetAPI.getLatestTrendReport(),
  })

  // Mock data for charts
  const downloadTrends = [
    { month: 'Jul', downloads: 45000 },
    { month: 'Aug', downloads: 52000 },
    { month: 'Sep', downloads: 61000 },
    { month: 'Oct', downloads: 74000 },
    { month: 'Nov', downloads: 89000 },
    { month: 'Dec', downloads: 98000 },
  ]

  const domainData = [
    { domain: 'CV', count: 320 },
    { domain: 'NLP', count: 280 },
    { domain: 'Audio', count: 150 },
    { domain: 'Tabular', count: 420 },
    { domain: 'RL', count: 80 },
  ]

  const totalDownloads = trendingDatasets?.reduce((sum, d) => sum + (d.downloads || 0), 0) || 0
  const totalDatasets = trendingDatasets?.length || 0
  const avgQuality = trendingDatasets?.reduce((sum, d) => sum + (d.quality_score || 0), 0) / (totalDatasets || 1) || 0

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="flex flex-wrap justify-between gap-4 items-center">
        <div>
          <h1 className="text-4xl font-black text-gray-900 dark:text-white mb-2">
            DataVault Analytics
          </h1>
          <p className="text-gray-600 dark:text-gray-400">Dataset discovery, curation, and trend analysis</p>
        </div>
        <div className="flex gap-3">
          <button className="btn-secondary" onClick={() => navigate('/catalog')}>
            <Database className="w-4 h-4 mr-2 inline" />
            Browse Catalog
          </button>
          <button className="btn-primary" onClick={() => navigate('/ingest')}>
            <Upload className="w-4 h-4 mr-2 inline" />
            Create Dataset
          </button>
        </div>
      </div>

      {/* Quick Stats */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        <div className="card cursor-pointer hover:shadow-lg transition-shadow" onClick={() => navigate('/catalog')}>
          <div className="flex items-center justify-between mb-2">
            <span className="text-sm text-gray-600 dark:text-gray-400">Total Datasets</span>
            <Database className="w-5 h-5 text-primary" />
          </div>
          <div className="text-3xl font-bold text-primary">{totalDatasets}</div>
          <div className="text-xs text-gray-500 mt-1">Click to browse</div>
        </div>
        <div className="card cursor-pointer hover:shadow-lg transition-shadow" onClick={() => navigate('/trends')}>
          <div className="flex items-center justify-between mb-2">
            <span className="text-sm text-gray-600 dark:text-gray-400">Trending Now</span>
            <TrendingUp className="w-5 h-5 text-green-500" />
          </div>
          <div className="text-3xl font-bold text-green-500">{trendingDatasets?.filter(d => d.trend_score && d.trend_score > 80).length || 0}</div>
          <div className="text-xs text-gray-500 mt-1">High trend score</div>
        </div>
        <div className="card">
          <div className="flex items-center justify-between mb-2">
            <span className="text-sm text-gray-600 dark:text-gray-400">Avg Quality</span>
            <Activity className="w-5 h-5 text-blue-500" />
          </div>
          <div className="text-3xl font-bold text-blue-500">{avgQuality.toFixed(1)}%</div>
          <div className="text-xs text-gray-500 mt-1">Dataset quality</div>
        </div>
        <div className="card cursor-pointer hover:shadow-lg transition-shadow" onClick={() => navigate('/ingest')}>
          <div className="flex items-center justify-between mb-2">
            <span className="text-sm text-gray-600 dark:text-gray-400">Create New</span>
            <Upload className="w-5 h-5 text-purple-500" />
          </div>
          <div className="text-3xl font-bold text-purple-500">+</div>
          <div className="text-xs text-gray-500 mt-1">Add dataset</div>
          <p className="text-gray-600 dark:text-gray-400">
            Track trending datasets, analyze patterns, and discover research opportunities
          </p>
        </div>
        <div className="flex items-center gap-2">
          <button className="btn-outline flex items-center gap-2">
            <span className="material-symbols-outlined text-lg">calendar_today</span>
            <span>Last 30 Days</span>
            <span className="material-symbols-outlined text-lg">expand_more</span>
          </button>
          <button 
            className="btn-primary flex items-center gap-2"
            onClick={() => navigate('/ingest')}
          >
            <Upload className="h-4 w-4" />
            New Dataset
          </button>
        </div>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
        <StatCard
          title="Total Downloads"
          value={totalDownloads.toLocaleString()}
          change="+5.2%"
          changeType="positive"
          icon={<TrendingUp className="h-6 w-6" />}
        />
        <StatCard
          title="Active Datasets"
          value={totalDatasets}
          change="+1.8%"
          changeType="positive"
          icon={<Database className="h-6 w-6" />}
        />
        <StatCard
          title="Avg Quality Score"
          value={`${Math.round(avgQuality)}%`}
          change="+3.1%"
          changeType="positive"
          icon={<Activity className="h-6 w-6" />}
        />
        <StatCard
          title="New This Week"
          value="24"
          change="+12%"
          changeType="positive"
          icon={<Upload className="h-6 w-6" />}
        />
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Download Trends */}
        <div className="card">
          <h3 className="text-lg font-bold mb-4">Download Trends</h3>
          <ResponsiveContainer width="100%" height={250}>
            <LineChart data={downloadTrends}>
              <CartesianGrid strokeDasharray="3 3" className="stroke-gray-200 dark:stroke-gray-700" />
              <XAxis 
                dataKey="month" 
                className="text-xs text-gray-600 dark:text-gray-400"
              />
              <YAxis className="text-xs text-gray-600 dark:text-gray-400" />
              <Tooltip 
                contentStyle={{ 
                  backgroundColor: 'rgb(var(--background-dark))',
                  border: '1px solid rgb(var(--border-color))',
                  borderRadius: '0.5rem',
                }}
              />
              <Line 
                type="monotone" 
                dataKey="downloads" 
                stroke="#3cc9b5" 
                strokeWidth={2}
                dot={{ fill: '#3cc9b5', r: 4 }}
              />
            </LineChart>
          </ResponsiveContainer>
        </div>

        {/* Domain Distribution */}
        <div className="card">
          <h3 className="text-lg font-bold mb-4">Datasets by Domain</h3>
          <ResponsiveContainer width="100%" height={250}>
            <BarChart data={domainData}>
              <CartesianGrid strokeDasharray="3 3" className="stroke-gray-200 dark:stroke-gray-700" />
              <XAxis 
                dataKey="domain" 
                className="text-xs text-gray-600 dark:text-gray-400"
              />
              <YAxis className="text-xs text-gray-600 dark:text-gray-400" />
              <Tooltip 
                contentStyle={{ 
                  backgroundColor: 'rgb(var(--background-dark))',
                  border: '1px solid rgb(var(--border-color))',
                  borderRadius: '0.5rem',
                }}
              />
              <Bar dataKey="count" fill="#132a53" radius={[8, 8, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Trending Datasets */}
      <div>
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-2xl font-bold text-gray-900 dark:text-white">
            Trending Datasets
          </h2>
          <button 
            className="text-sm text-primary hover:text-primary/80 font-medium"
            onClick={() => navigate('/catalog')}
          >
            View All →
          </button>
        </div>

        {error && (
          <Alert
            type="error"
            title="Error Loading Datasets"
            message="Failed to fetch trending datasets. Please try again later."
          />
        )}

        {isLoading && <LoadingSpinner />}

        {trendingDatasets && (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {trendingDatasets.slice(0, 6).map((dataset) => (
              <DatasetCard
                key={dataset.id}
                dataset={dataset}
                onClick={() => navigate(`/catalog/${dataset.id}`)}
              />
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
