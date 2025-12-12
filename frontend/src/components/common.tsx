import { AlertCircle, CheckCircle, Info, XCircle } from 'lucide-react'

interface StatCardProps {
  title: string
  value: string | number
  change?: string
  changeType?: 'positive' | 'negative' | 'neutral'
  icon?: React.ReactNode
}

export function StatCard({ title, value, change, changeType = 'neutral', icon }: StatCardProps) {
  const changeColors = {
    positive: 'text-secondary',
    negative: 'text-red-500',
    neutral: 'text-accent',
  }

  return (
    <div className="card">
      <div className="flex items-start justify-between">
        <div className="flex-1">
          <p className="text-gray-600 dark:text-gray-400 text-sm font-medium mb-1">{title}</p>
          <p className="text-3xl font-bold text-gray-900 dark:text-white tracking-tight">{value}</p>
          {change && (
            <p className={`text-sm font-medium mt-1 ${changeColors[changeType]}`}>
              {change}
            </p>
          )}
        </div>
        {icon && (
          <div className="flex h-12 w-12 items-center justify-center rounded-lg bg-primary/10 text-primary">
            {icon}
          </div>
        )}
      </div>
    </div>
  )
}

interface DatasetCardProps {
  dataset: {
    id: string
    name: string
    source: string
    description?: string
    domain?: string
    downloads?: number
    stars?: number
    trend_score?: number
    quality_score?: number
    tags?: string[]
  }
  onClick?: () => void
}

export function DatasetCard({ dataset, onClick }: DatasetCardProps) {
  return (
    <div
      className="card hover:shadow-lg transition-shadow cursor-pointer"
      onClick={onClick}
    >
      <div className="flex items-start justify-between mb-3">
        <div className="flex-1">
          <h3 className="text-lg font-bold text-gray-900 dark:text-white mb-1">
            {dataset.name}
          </h3>
          <div className="flex items-center gap-2 text-sm text-gray-600 dark:text-gray-400">
            <span className="capitalize">{dataset.source}</span>
            {dataset.domain && (
              <>
                <span>•</span>
                <span>{dataset.domain}</span>
              </>
            )}
          </div>
        </div>
        {dataset.quality_score !== undefined && (
          <div className="flex items-center gap-1 px-2 py-1 rounded-full bg-secondary/10 text-secondary text-xs font-medium">
            <CheckCircle className="h-3 w-3" />
            {Math.round(dataset.quality_score)}%
          </div>
        )}
      </div>

      {dataset.description && (
        <p className="text-sm text-gray-600 dark:text-gray-400 mb-3 line-clamp-2">
          {dataset.description}
        </p>
      )}

      <div className="flex items-center justify-between">
        <div className="flex items-center gap-4 text-sm text-gray-600 dark:text-gray-400">
          {dataset.downloads !== undefined && (
            <span className="flex items-center gap-1">
              <span className="material-symbols-outlined text-base">download</span>
              {dataset.downloads.toLocaleString()}
            </span>
          )}
          {dataset.stars !== undefined && (
            <span className="flex items-center gap-1">
              <span className="material-symbols-outlined text-base">star</span>
              {dataset.stars.toLocaleString()}
            </span>
          )}
          {dataset.trend_score !== undefined && (
            <span className="flex items-center gap-1">
              <span className="material-symbols-outlined text-base">trending_up</span>
              {Math.round(dataset.trend_score)}
            </span>
          )}
        </div>
      </div>

      {dataset.tags && dataset.tags.length > 0 && (
        <div className="flex flex-wrap gap-2 mt-3">
          {dataset.tags.slice(0, 3).map((tag) => (
            <span
              key={tag}
              className="px-2 py-1 bg-gray-100 dark:bg-gray-800 rounded text-xs font-medium text-gray-700 dark:text-gray-300"
            >
              {tag}
            </span>
          ))}
          {dataset.tags.length > 3 && (
            <span className="px-2 py-1 text-xs font-medium text-gray-500">
              +{dataset.tags.length - 3}
            </span>
          )}
        </div>
      )}
    </div>
  )
}

interface LoadingSpinnerProps {
  size?: 'sm' | 'md' | 'lg'
}

export function LoadingSpinner({ size = 'md' }: LoadingSpinnerProps) {
  const sizes = {
    sm: 'h-4 w-4',
    md: 'h-8 w-8',
    lg: 'h-12 w-12',
  }

  return (
    <div className="flex items-center justify-center p-8">
      <div className={`animate-spin rounded-full border-b-2 border-primary ${sizes[size]}`}></div>
    </div>
  )
}

interface EmptyStateProps {
  icon?: React.ReactNode
  title: string
  description?: string
  action?: React.ReactNode
}

export function EmptyState({ icon, title, description, action }: EmptyStateProps) {
  return (
    <div className="flex flex-col items-center justify-center p-12 text-center">
      {icon && (
        <div className="flex h-16 w-16 items-center justify-center rounded-full bg-gray-100 dark:bg-gray-800 text-gray-400 mb-4">
          {icon}
        </div>
      )}
      <h3 className="text-lg font-bold text-gray-900 dark:text-white mb-2">{title}</h3>
      {description && (
        <p className="text-sm text-gray-600 dark:text-gray-400 mb-4 max-w-md">{description}</p>
      )}
      {action}
    </div>
  )
}

interface AlertProps {
  type?: 'info' | 'success' | 'warning' | 'error'
  title?: string
  message: string
}

export function Alert({ type = 'info', title, message }: AlertProps) {
  const config = {
    info: {
      icon: Info,
      bg: 'bg-blue-50 dark:bg-blue-900/20',
      border: 'border-blue-200 dark:border-blue-800',
      iconColor: 'text-blue-600 dark:text-blue-400',
      textColor: 'text-blue-900 dark:text-blue-100',
    },
    success: {
      icon: CheckCircle,
      bg: 'bg-green-50 dark:bg-green-900/20',
      border: 'border-green-200 dark:border-green-800',
      iconColor: 'text-green-600 dark:text-green-400',
      textColor: 'text-green-900 dark:text-green-100',
    },
    warning: {
      icon: AlertCircle,
      bg: 'bg-yellow-50 dark:bg-yellow-900/20',
      border: 'border-yellow-200 dark:border-yellow-800',
      iconColor: 'text-yellow-600 dark:text-yellow-400',
      textColor: 'text-yellow-900 dark:text-yellow-100',
    },
    error: {
      icon: XCircle,
      bg: 'bg-red-50 dark:bg-red-900/20',
      border: 'border-red-200 dark:border-red-800',
      iconColor: 'text-red-600 dark:text-red-400',
      textColor: 'text-red-900 dark:text-red-100',
    },
  }

  const { icon: Icon, bg, border, iconColor, textColor } = config[type]

  return (
    <div className={`flex gap-3 p-4 rounded-lg border ${bg} ${border}`}>
      <Icon className={`h-5 w-5 flex-shrink-0 ${iconColor}`} />
      <div>
        {title && <p className={`font-medium ${textColor} mb-1`}>{title}</p>}
        <p className={`text-sm ${textColor}`}>{message}</p>
      </div>
    </div>
  )
}
