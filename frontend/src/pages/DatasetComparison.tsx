import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { datasetAPI } from '../api/client';
import { Plus, X, TrendingUp, Download, Star, CheckCircle, AlertTriangle } from 'lucide-react';
import { LoadingSpinner, Alert } from '../components/common';

export default function DatasetComparison() {
  const [selectedDatasets, setSelectedDatasets] = useState<string[]>([]);
  const [searchQuery, setSearchQuery] = useState('');

  const { data: searchResults, isLoading: searchLoading } = useQuery({
    queryKey: ['datasetSearch', searchQuery],
    queryFn: () => datasetAPI.searchDatasets(searchQuery),
    enabled: searchQuery.length > 2,
  });

  const datasetsQuery = useQuery({
    queryKey: ['comparisonDatasets', selectedDatasets],
    queryFn: async () => {
      return Promise.all(selectedDatasets.map(id => datasetAPI.getDatasetById(id)));
    },
    enabled: selectedDatasets.length > 0,
  });

  const addDataset = (id: string) => {
    if (selectedDatasets.length < 4 && !selectedDatasets.includes(id)) {
      setSelectedDatasets([...selectedDatasets, id]);
      setSearchQuery('');
    }
  };

  const removeDataset = (id: string) => {
    setSelectedDatasets(selectedDatasets.filter(dsId => dsId !== id));
  };

  const datasets = datasetsQuery.data || [];

  const comparisonMetrics = [
    { key: 'size', label: 'Dataset Size', format: (val: any) => val || 'N/A' },
    { key: 'downloads', label: 'Downloads', format: (val: number) => val?.toLocaleString() || 'N/A' },
    { key: 'stars', label: 'Stars', format: (val: number) => val?.toLocaleString() || 'N/A' },
    { key: 'trend_score', label: 'Trend Score', format: (val: number) => val?.toFixed(1) || 'N/A' },
    { key: 'quality_score', label: 'Quality Score', format: (val: number) => val ? `${val}%` : 'N/A' },
    { key: 'created_at', label: 'Created', format: (val: string) => val ? new Date(val).toLocaleDateString() : 'N/A' },
    { key: 'updated_at', label: 'Last Updated', format: (val: string) => val ? new Date(val).toLocaleDateString() : 'N/A' },
  ];

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-primary">Dataset Comparison</h1>
        <p className="text-secondary mt-1">Compare up to 4 datasets side-by-side</p>
      </div>

      {/* Dataset Selector */}
      <div className="card">
        <h3 className="text-lg font-semibold text-primary mb-4">Select Datasets to Compare</h3>
        <div className="relative">
          <input
            type="text"
            placeholder="Search for datasets..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="input-field w-full"
            disabled={selectedDatasets.length >= 4}
          />
          {searchLoading && (
            <div className="absolute right-3 top-3">
              <LoadingSpinner size="sm" />
            </div>
          )}
        </div>

        {/* Search Results */}
        {searchQuery.length > 2 && searchResults && (
          <div className="mt-3 border border-gray-200 rounded-lg max-h-60 overflow-y-auto">
            {searchResults.map((dataset: any) => (
              <div
                key={dataset.id}
                className="p-3 hover:bg-gray-50 cursor-pointer flex items-center justify-between"
                onClick={() => addDataset(dataset.id)}
              >
                <div>
                  <div className="font-medium text-primary">{dataset.name}</div>
                  <div className="text-sm text-secondary">{dataset.source} • {dataset.domain}</div>
                </div>
                <button className="btn-secondary text-sm">
                  <Plus className="w-4 h-4" />
                </button>
              </div>
            ))}
          </div>
        )}

        {/* Selected Datasets Pills */}
        <div className="flex flex-wrap gap-2 mt-4">
          {selectedDatasets.map(id => {
            const dataset = datasets.find((d: any) => d.id === id);
            return (
              <div key={id} className="flex items-center gap-2 px-3 py-2 bg-secondary/10 rounded-full">
                <span className="text-sm font-medium text-primary">{dataset?.name || id}</span>
                <button onClick={() => removeDataset(id)} className="text-secondary hover:text-red-500">
                  <X className="w-4 h-4" />
                </button>
              </div>
            );
          })}
        </div>
      </div>

      {/* Comparison Table */}
      {selectedDatasets.length > 0 && (
        <div className="card overflow-x-auto">
          <h3 className="text-lg font-semibold text-primary mb-4">Comparison Results</h3>
          
          {datasetsQuery.isLoading ? (
            <div className="flex justify-center py-8">
              <LoadingSpinner size="lg" />
            </div>
          ) : (
            <table className="w-full">
              <thead>
                <tr className="border-b-2 border-gray-200">
                  <th className="text-left py-3 px-4 text-sm font-semibold text-secondary w-40">Metric</th>
                  {datasets.map((dataset: any) => (
                    <th key={dataset.id} className="text-left py-3 px-4 text-sm font-semibold text-primary min-w-48">
                      <div className="flex items-center gap-2">
                        <span className="truncate">{dataset.name}</span>
                      </div>
                      <div className="text-xs text-secondary font-normal mt-1">{dataset.source}</div>
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {/* Basic Info */}
                <tr className="border-b border-gray-100">
                  <td className="py-3 px-4 text-sm font-medium text-secondary">Domain</td>
                  {datasets.map((dataset: any) => (
                    <td key={dataset.id} className="py-3 px-4">
                      <span className="text-sm px-2 py-1 rounded bg-blue-100 text-blue-700">
                        {dataset.domain}
                      </span>
                    </td>
                  ))}
                </tr>

                {/* Metrics */}
                {comparisonMetrics.map(metric => (
                  <tr key={metric.key} className="border-b border-gray-100">
                    <td className="py-3 px-4 text-sm font-medium text-secondary">{metric.label}</td>
                    {datasets.map((dataset: any) => (
                      <td key={dataset.id} className="py-3 px-4 text-sm text-primary">
                        {metric.format(dataset[metric.key])}
                      </td>
                    ))}
                  </tr>
                ))}

                {/* Description */}
                <tr className="border-b border-gray-100">
                  <td className="py-3 px-4 text-sm font-medium text-secondary align-top">Description</td>
                  {datasets.map((dataset: any) => (
                    <td key={dataset.id} className="py-3 px-4 text-sm text-secondary">
                      <div className="line-clamp-3">{dataset.description}</div>
                    </td>
                  ))}
                </tr>

                {/* Tags */}
                <tr className="border-b border-gray-100">
                  <td className="py-3 px-4 text-sm font-medium text-secondary align-top">Tags</td>
                  {datasets.map((dataset: any) => (
                    <td key={dataset.id} className="py-3 px-4">
                      <div className="flex flex-wrap gap-1">
                        {dataset.tags?.slice(0, 5).map((tag: string, idx: number) => (
                          <span key={idx} className="text-xs px-2 py-1 bg-gray-100 text-secondary rounded">
                            {tag}
                          </span>
                        ))}
                      </div>
                    </td>
                  ))}
                </tr>

                {/* Winner Indicators */}
                <tr className="bg-gray-50">
                  <td className="py-3 px-4 text-sm font-medium text-secondary">Best For</td>
                  {datasets.map((dataset: any, idx: number) => {
                    const scores = {
                      trending: dataset.trend_score || 0,
                      quality: dataset.quality_score || 0,
                      popularity: dataset.downloads || 0,
                    };
                    const maxTrend = Math.max(...datasets.map((d: any) => d.trend_score || 0));
                    const maxQuality = Math.max(...datasets.map((d: any) => d.quality_score || 0));
                    const maxPop = Math.max(...datasets.map((d: any) => d.downloads || 0));

                    return (
                      <td key={dataset.id} className="py-3 px-4">
                        <div className="space-y-1">
                          {scores.trending === maxTrend && maxTrend > 0 && (
                            <div className="flex items-center gap-1 text-xs text-accent">
                              <TrendingUp className="w-3 h-3" />
                              Most Trending
                            </div>
                          )}
                          {scores.quality === maxQuality && maxQuality > 0 && (
                            <div className="flex items-center gap-1 text-xs text-green-600">
                              <CheckCircle className="w-3 h-3" />
                              Highest Quality
                            </div>
                          )}
                          {scores.popularity === maxPop && maxPop > 0 && (
                            <div className="flex items-center gap-1 text-xs text-blue-600">
                              <Star className="w-3 h-3" />
                              Most Popular
                            </div>
                          )}
                        </div>
                      </td>
                    );
                  })}
                </tr>
              </tbody>
            </table>
          )}
        </div>
      )}

      {/* Empty State */}
      {selectedDatasets.length === 0 && (
        <div className="card text-center py-12">
          <AlertTriangle className="w-12 h-12 text-secondary mx-auto mb-4" />
          <h3 className="text-lg font-semibold text-primary mb-2">No Datasets Selected</h3>
          <p className="text-secondary">Search and select datasets above to start comparing</p>
        </div>
      )}
    </div>
  );
}
