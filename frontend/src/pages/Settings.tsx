import { useState } from 'react';
import { Save, Key, Database, Bell, Globe, Shield, Zap } from 'lucide-react';
import { Alert } from '../components/common';

export default function Settings() {
  const [saved, setSaved] = useState(false);
  const [settings, setSettings] = useState({
    groqApiKey: '',
    kaggleUsername: '',
    kaggleKey: '',
    githubToken: '',
    huggingfaceToken: '',
    emailNotifications: true,
    trendAlerts: false,
    autoClean: true,
    qualityThreshold: 75,
    embedModel: 'sentence-transformers/all-mpnet-base-v2',
    llmModel: 'llama-3.1-70b-versatile',
    trendSchedule: 'weekly',
    maxConcurrentJobs: 4,
  });

  const handleSave = () => {
    // In real app, save to backend
    setSaved(true);
    setTimeout(() => setSaved(false), 3000);
  };

  const handleChange = (key: string, value: any) => {
    setSettings({ ...settings, [key]: value });
  };

  return (
    <div className="p-6 space-y-6 max-w-4xl mx-auto">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-primary">Settings</h1>
        <p className="text-secondary mt-1">Manage your application preferences and API keys</p>
      </div>

      {saved && (
        <Alert type="success" title="Settings Saved" message="Your preferences have been updated successfully." />
      )}

      {/* API Keys Section */}
      <div className="card">
        <div className="flex items-center gap-3 mb-4">
          <Key className="w-5 h-5 text-accent" />
          <h2 className="text-xl font-semibold text-primary">API Keys</h2>
        </div>
        <div className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-secondary mb-2">
              Groq API Key
            </label>
            <input
              type="password"
              value={settings.groqApiKey}
              onChange={(e) => handleChange('groqApiKey', e.target.value)}
              placeholder="gsk_..."
              className="input-field w-full"
            />
            <p className="text-xs text-secondary mt-1">
              Used for LLM-powered features. Get your key from{' '}
              <a href="https://console.groq.com" target="_blank" rel="noopener noreferrer" className="text-accent hover:underline">
                console.groq.com
              </a>
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-secondary mb-2">
                Kaggle Username
              </label>
              <input
                type="text"
                value={settings.kaggleUsername}
                onChange={(e) => handleChange('kaggleUsername', e.target.value)}
                className="input-field w-full"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-secondary mb-2">
                Kaggle API Key
              </label>
              <input
                type="password"
                value={settings.kaggleKey}
                onChange={(e) => handleChange('kaggleKey', e.target.value)}
                className="input-field w-full"
              />
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium text-secondary mb-2">
              GitHub Personal Access Token
            </label>
            <input
              type="password"
              value={settings.githubToken}
              onChange={(e) => handleChange('githubToken', e.target.value)}
              placeholder="github_pat_..."
              className="input-field w-full"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-secondary mb-2">
              HuggingFace Token
            </label>
            <input
              type="password"
              value={settings.huggingfaceToken}
              onChange={(e) => handleChange('huggingfaceToken', e.target.value)}
              placeholder="hf_..."
              className="input-field w-full"
            />
          </div>
        </div>
      </div>

      {/* AI Model Settings */}
      <div className="card">
        <div className="flex items-center gap-3 mb-4">
          <Zap className="w-5 h-5 text-accent" />
          <h2 className="text-xl font-semibold text-primary">AI Model Configuration</h2>
        </div>
        <div className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-secondary mb-2">
              LLM Model
            </label>
            <select
              value={settings.llmModel}
              onChange={(e) => handleChange('llmModel', e.target.value)}
              className="input-field w-full"
            >
              <option value="llama-3.1-70b-versatile">Llama 3.1 70B Versatile</option>
              <option value="llama-3.1-8b-instant">Llama 3.1 8B Instant</option>
              <option value="mixtral-8x7b-32768">Mixtral 8x7B</option>
              <option value="gemma2-9b-it">Gemma 2 9B IT</option>
            </select>
            <p className="text-xs text-secondary mt-1">
              Model used for dataset enrichment, chat, and analysis
            </p>
          </div>

          <div>
            <label className="block text-sm font-medium text-secondary mb-2">
              Embedding Model
            </label>
            <select
              value={settings.embedModel}
              onChange={(e) => handleChange('embedModel', e.target.value)}
              className="input-field w-full"
            >
              <option value="sentence-transformers/all-mpnet-base-v2">all-mpnet-base-v2 (768d)</option>
              <option value="sentence-transformers/all-MiniLM-L6-v2">all-MiniLM-L6-v2 (384d)</option>
            </select>
            <p className="text-xs text-secondary mt-1">
              Model used for semantic search and similarity
            </p>
          </div>
        </div>
      </div>

      {/* Data Processing Settings */}
      <div className="card">
        <div className="flex items-center gap-3 mb-4">
          <Database className="w-5 h-5 text-accent" />
          <h2 className="text-xl font-semibold text-primary">Data Processing</h2>
        </div>
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <div className="text-sm font-medium text-primary">Auto-Clean Datasets</div>
              <div className="text-xs text-secondary mt-1">
                Automatically apply cleaning operations on ingestion
              </div>
            </div>
            <label className="relative inline-flex items-center cursor-pointer">
              <input
                type="checkbox"
                checked={settings.autoClean}
                onChange={(e) => handleChange('autoClean', e.target.checked)}
                className="sr-only peer"
              />
              <div className="w-11 h-6 bg-gray-200 peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-accent/20 rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-accent"></div>
            </label>
          </div>

          <div>
            <label className="block text-sm font-medium text-secondary mb-2">
              Quality Threshold (%)
            </label>
            <div className="flex items-center gap-4">
              <input
                type="range"
                min="0"
                max="100"
                value={settings.qualityThreshold}
                onChange={(e) => handleChange('qualityThreshold', parseInt(e.target.value))}
                className="flex-1"
              />
              <span className="text-sm font-semibold text-primary w-12">{settings.qualityThreshold}%</span>
            </div>
            <p className="text-xs text-secondary mt-1">
              Minimum quality score required for dataset approval
            </p>
          </div>

          <div>
            <label className="block text-sm font-medium text-secondary mb-2">
              Max Concurrent Jobs
            </label>
            <input
              type="number"
              min="1"
              max="10"
              value={settings.maxConcurrentJobs}
              onChange={(e) => handleChange('maxConcurrentJobs', parseInt(e.target.value))}
              className="input-field w-32"
            />
            <p className="text-xs text-secondary mt-1">
              Maximum number of parallel processing jobs
            </p>
          </div>
        </div>
      </div>

      {/* Notifications Settings */}
      <div className="card">
        <div className="flex items-center gap-3 mb-4">
          <Bell className="w-5 h-5 text-accent" />
          <h2 className="text-xl font-semibold text-primary">Notifications</h2>
        </div>
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <div className="text-sm font-medium text-primary">Email Notifications</div>
              <div className="text-xs text-secondary mt-1">
                Receive email updates for completed jobs
              </div>
            </div>
            <label className="relative inline-flex items-center cursor-pointer">
              <input
                type="checkbox"
                checked={settings.emailNotifications}
                onChange={(e) => handleChange('emailNotifications', e.target.checked)}
                className="sr-only peer"
              />
              <div className="w-11 h-6 bg-gray-200 peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-accent/20 rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-accent"></div>
            </label>
          </div>

          <div className="flex items-center justify-between">
            <div>
              <div className="text-sm font-medium text-primary">Trend Alerts</div>
              <div className="text-xs text-secondary mt-1">
                Get notified about new trending datasets
              </div>
            </div>
            <label className="relative inline-flex items-center cursor-pointer">
              <input
                type="checkbox"
                checked={settings.trendAlerts}
                onChange={(e) => handleChange('trendAlerts', e.target.checked)}
                className="sr-only peer"
              />
              <div className="w-11 h-6 bg-gray-200 peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-accent/20 rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-accent"></div>
            </label>
          </div>

          <div>
            <label className="block text-sm font-medium text-secondary mb-2">
              Trend Analysis Schedule
            </label>
            <select
              value={settings.trendSchedule}
              onChange={(e) => handleChange('trendSchedule', e.target.value)}
              className="input-field w-48"
            >
              <option value="daily">Daily</option>
              <option value="weekly">Weekly</option>
              <option value="monthly">Monthly</option>
            </select>
          </div>
        </div>
      </div>

      {/* Save Button */}
      <div className="flex justify-end">
        <button onClick={handleSave} className="btn-primary flex items-center gap-2">
          <Save className="w-4 h-4" />
          Save Settings
        </button>
      </div>
    </div>
  );
}
