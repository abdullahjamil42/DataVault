import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { datasetAPI } from '../api/client';
import { TrendingUp, Calendar, Filter, Download, ExternalLink } from 'lucide-react';
import { LineChart, Line, BarChart, Bar, PieChart, Pie, Cell, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { LoadingSpinner, Alert } from '../components/common';

const COLORS = ['#132a53', '#3cc9b5', '#ffb547', '#e63946', '#06ffa5', '#9d4edd'];

export default function TrendAnalytics() {
  const [timeRange, setTimeRange] = useState('30d');
  const [platform, setPlatform] = useState('all');
  const [showTimeMenu, setShowTimeMenu] = useState(false);
  const [showPlatformMenu, setShowPlatformMenu] = useState(false);

  const { data: trendingDatasets, isLoading, error } = useQuery({
    queryKey: ['trendingDatasets', platform, timeRange],
    queryFn: () => datasetAPI.getTrendingDatasets(50, parseInt(timeRange.replace('d', ''))),
  });

  const { data: trendReport } = useQuery({
    queryKey: ['trendReport'],
    queryFn: () => datasetAPI.getLatestTrendReport(),
    retry: false,
  });

  if (isLoading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <LoadingSpinner size="lg" />
      </div>
    );
  }

  if (error) {
    return (
      <div className="p-6">
        <Alert type="error" title="Failed to load trend analytics" message="Please try again later." />
      </div>
    );
  }

  // Mock trend data over time
  const trendOverTime = [
    { date: '2 weeks ago', ai: 45, ml: 38, nlp: 28, cv: 22 },
    { date: '1 week ago', ai: 52, ml: 42, nlp: 35, cv: 28 },
    { date: 'Now', ai: 68, ml: 55, nlp: 48, cv: 38 },
  ];

  // Domain distribution from trending datasets
  const domainData = trendingDatasets?.slice(0, 6).map((ds: any, idx: number) => ({
    name: ds.domain || 'Other',
    value: Math.floor(Math.random() * 100) + 20,
    color: COLORS[idx % COLORS.length],
  })) || [];

  // Platform distribution
  const platformData = [
    { name: 'Kaggle', value: 45, downloads: 125000 },
    { name: 'GitHub', value: 35, downloads: 89000 },
    { name: 'HuggingFace', value: 20, downloads: 56000 },
  ];

  // Growth metrics
  const growthMetrics = [
    { metric: 'New Datasets', value: trendReport?.datasets_analyzed || 124, change: '+12%', trend: 'up' },
    { metric: 'Total Downloads', value: '2.4M', change: '+18%', trend: 'up' },
    { metric: 'Avg Trend Score', value: '78.5', change: '+5%', trend: 'up' },
    { metric: 'Active Contributors', value: '1.2K', change: '+8%', trend: 'up' },
  ];

  // Export report function
  const exportReport = () => {
    const reportData = {
      generated_at: new Date().toISOString(),
      time_range: timeRange,
      platform: platform,
      growth_metrics: growthMetrics,
      trending_datasets: trendingDatasets?.slice(0, 10),
      trend_report: trendReport,
    };
    
    const blob = new Blob([JSON.stringify(reportData, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `trend-report-${timeRange}-${Date.now()}.json`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  };

  // Open dataset in new tab
  const openDataset = (dataset: any) => {
    if (dataset.source_url) {
      window.open(dataset.source_url, '_blank', 'noopener,noreferrer');
    } else if (dataset.id) {
      window.open(`/catalog/${dataset.id}`, '_blank', 'noopener,noreferrer');
    }
  };

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-primary">Trend Analytics</h1>
          <p className="text-secondary mt-1">Comprehensive dataset trend analysis and insights</p>
        </div>
        <div className="flex gap-3">
          <div className="relative">
            <button 
              className="btn-secondary flex items-center gap-2"
              onClick={() => setShowTimeMenu(!showTimeMenu)}
            >
              <Calendar className="w-4 h-4" />
              {timeRange === '7d' ? 'Last 7 Days' : timeRange === '30d' ? 'Last 30 Days' : 'Last 90 Days'}
            </button>
            {showTimeMenu && (
              <div className="absolute right-0 mt-2 w-48 bg-white dark:bg-gray-800 rounded-lg shadow-lg border border-gray-200 dark:border-gray-700 z-10">
                <button 
                  className="w-full text-left px-4 py-2 hover:bg-gray-100 dark:hover:bg-gray-700 rounded-t-lg"
                  onClick={() => { setTimeRange('7d'); setShowTimeMenu(false); }}
                >
                  Last 7 Days
                </button>
                <button 
                  className="w-full text-left px-4 py-2 hover:bg-gray-100 dark:hover:bg-gray-700"
                  onClick={() => { setTimeRange('30d'); setShowTimeMenu(false); }}
                >
                  Last 30 Days
                </button>
                <button 
                  className="w-full text-left px-4 py-2 hover:bg-gray-100 dark:hover:bg-gray-700 rounded-b-lg"
                  onClick={() => { setTimeRange('90d'); setShowTimeMenu(false); }}
                >
                  Last 90 Days
                </button>
              </div>
            )}
          </div>
          <button 
            className="btn-primary flex items-center gap-2"
            onClick={exportReport}
          >
            <Download className="w-4 h-4" />
            Export Report
          </button>
        </div>
      </div>

      {/* Growth Metrics */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        {growthMetrics.map((metric, idx) => (
          <div key={idx} className="card">
            <div className="flex items-center justify-between mb-2">
              <span className="text-sm text-secondary">{metric.metric}</span>
              <span className={`text-xs px-2 py-1 rounded ${metric.trend === 'up' ? 'bg-green-100 text-green-700' : 'bg-red-100 text-red-700'}`}>
                {metric.change}
              </span>
            </div>
            <div className="text-2xl font-bold text-primary">{metric.value}</div>
          </div>
        ))}
      </div>

      {/* Charts Row 1 */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Trend Growth Over Time */}
        <div className="card">
          <h3 className="text-lg font-semibold text-primary mb-4 flex items-center gap-2">
            <TrendingUp className="w-5 h-5 text-accent" />
            Trend Growth by Domain
          </h3>
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={trendOverTime}>
              <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
              <XAxis dataKey="date" stroke="#6b7280" />
              <YAxis stroke="#6b7280" />
              <Tooltip />
              <Legend />
              <Line type="monotone" dataKey="ai" stroke="#132a53" strokeWidth={2} name="AI" />
              <Line type="monotone" dataKey="ml" stroke="#3cc9b5" strokeWidth={2} name="ML" />
              <Line type="monotone" dataKey="nlp" stroke="#ffb547" strokeWidth={2} name="NLP" />
              <Line type="monotone" dataKey="cv" stroke="#e63946" strokeWidth={2} name="Computer Vision" />
            </LineChart>
          </ResponsiveContainer>
        </div>

        {/* Domain Distribution */}
        <div className="card">
          <h3 className="text-lg font-semibold text-primary mb-4">Domain Distribution</h3>
          <ResponsiveContainer width="100%" height={300}>
            <PieChart>
              <Pie
                data={domainData}
                cx="50%"
                cy="50%"
                labelLine={false}
                label={({ name, percent }) => `${name}: ${(percent * 100).toFixed(0)}%`}
                outerRadius={100}
                fill="#8884d8"
                dataKey="value"
              >
                {domainData.map((entry: any, index: number) => (
                  <Cell key={`cell-${index}`} fill={entry.color} />
                ))}
              </Pie>
              <Tooltip />
            </PieChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Charts Row 2 */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Platform Performance */}
        <div className="card">
          <h3 className="text-lg font-semibold text-primary mb-4">Platform Performance</h3>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={platformData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
              <XAxis dataKey="name" stroke="#6b7280" />
              <YAxis stroke="#6b7280" />
              <Tooltip />
              <Legend />
              <Bar dataKey="value" fill="#3cc9b5" name="Datasets %" />
              <Bar dataKey="downloads" fill="#ffb547" name="Downloads" />
            </BarChart>
          </ResponsiveContainer>
        </div>

        {/* Top Trending Keywords */}
        <div className="card">
          <h3 className="text-lg font-semibold text-primary mb-4">Top Trending Keywords</h3>
          <div className="space-y-3">
            {['transformer', 'llm', 'pytorch', 'computer-vision', 'nlp', 'classification'].map((keyword, idx) => (
              <div key={idx} className="flex items-center justify-between">
                <span className="text-sm font-medium text-primary">{keyword}</span>
                <div className="flex items-center gap-3">
                  <div className="w-32 bg-gray-200 rounded-full h-2">
                    <div
                      className="bg-accent h-2 rounded-full"
                      style={{ width: `${100 - idx * 15}%` }}
                    />
                  </div>
                  <span className="text-xs text-secondary w-8">{100 - idx * 15}%</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Top Trending Datasets Table */}
      <div className="card">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-lg font-semibold text-primary">Top Trending Datasets</h3>
          <div className="relative">
            <button 
              className="btn-secondary text-sm flex items-center gap-2"
              onClick={() => setShowPlatformMenu(!showPlatformMenu)}
            >
              <Filter className="w-4 h-4" />
              {platform === 'all' ? 'All Platforms' : platform.charAt(0).toUpperCase() + platform.slice(1)}
            </button>
            {showPlatformMenu && (
              <div className="absolute right-0 mt-2 w-48 bg-white dark:bg-gray-800 rounded-lg shadow-lg border border-gray-200 dark:border-gray-700 z-10">
                <button 
                  className="w-full text-left px-4 py-2 hover:bg-gray-100 dark:hover:bg-gray-700 rounded-t-lg"
                  onClick={() => { setPlatform('all'); setShowPlatformMenu(false); }}
                >
                  All Platforms
                </button>
                <button 
                  className="w-full text-left px-4 py-2 hover:bg-gray-100 dark:hover:bg-gray-700"
                  onClick={() => { setPlatform('kaggle'); setShowPlatformMenu(false); }}
                >
                  Kaggle
                </button>
                <button 
                  className="w-full text-left px-4 py-2 hover:bg-gray-100 dark:hover:bg-gray-700"
                  onClick={() => { setPlatform('github'); setShowPlatformMenu(false); }}
                >
                  GitHub
                </button>
                <button 
                  className="w-full text-left px-4 py-2 hover:bg-gray-100 dark:hover:bg-gray-700 rounded-b-lg"
                  onClick={() => { setPlatform('huggingface'); setShowPlatformMenu(false); }}
                >
                  HuggingFace
                </button>
              </div>
            )}
          </div>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="border-b border-gray-200">
                <th className="text-left py-3 px-4 text-sm font-semibold text-secondary">Rank</th>
                <th className="text-left py-3 px-4 text-sm font-semibold text-secondary">Dataset</th>
                <th className="text-left py-3 px-4 text-sm font-semibold text-secondary">Platform</th>
                <th className="text-left py-3 px-4 text-sm font-semibold text-secondary">Domain</th>
                <th className="text-left py-3 px-4 text-sm font-semibold text-secondary">Trend Score</th>
                <th className="text-left py-3 px-4 text-sm font-semibold text-secondary">Downloads</th>
                <th className="text-left py-3 px-4 text-sm font-semibold text-secondary">Action</th>
              </tr>
            </thead>
            <tbody>
              {trendingDatasets?.slice(0, 10).map((dataset: any, idx: number) => (
                <tr key={dataset.id} className="border-b border-gray-100 hover:bg-gray-50">
                  <td className="py-3 px-4">
                    <span className="font-semibold text-primary">{idx + 1}</span>
                  </td>
                  <td className="py-3 px-4">
                    <div className="font-medium text-primary">{dataset.name}</div>
                  </td>
                  <td className="py-3 px-4">
                    <span className="text-sm px-2 py-1 rounded bg-blue-100 text-blue-700">
                      {dataset.source}
                    </span>
                  </td>
                  <td className="py-3 px-4 text-sm text-secondary">{dataset.domain}</td>
                  <td className="py-3 px-4">
                    <span className="font-semibold text-accent">{dataset.trend_score || 85}</span>
                  </td>
                  <td className="py-3 px-4 text-sm text-secondary">
                    {dataset.downloads?.toLocaleString() || 'N/A'}
                  </td>
                  <td className="py-3 px-4">
                    <button 
                      className="text-secondary hover:text-accent"
                      onClick={() => openDataset(dataset)}
                      title="Open in new tab"
                    >
                      <ExternalLink className="w-4 h-4" />
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
