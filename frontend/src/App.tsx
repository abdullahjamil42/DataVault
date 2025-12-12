import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import Layout from './components/Layout'
import Dashboard from './pages/Dashboard';
import DatasetCatalog from './pages/DatasetCatalog';
import DatasetDetails from './pages/DatasetDetails';
import DataIngestion from './pages/DataIngestion';
import CleanerAgent from './pages/CleanerAgent';
import QAReview from './pages/QAReview';
import Chat from './pages/Chat';
import TrendAnalytics from './pages/TrendAnalytics';
import DatasetComparison from './pages/DatasetComparison';
import CurationHistory from './pages/CurationHistory';
import Settings from './pages/Settings';

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Layout />}>
          <Route index element={<Navigate to="/dashboard" replace />} />
          <Route path="dashboard" element={<Dashboard />} />
          <Route path="catalog" element={<DatasetCatalog />} />
          <Route path="catalog/:id" element={<DatasetDetails />} />
          <Route path="ingest" element={<DataIngestion />} />
          <Route path="ingest/:jobId/clean" element={<CleanerAgent />} />
          <Route path="ingest/:jobId/qa" element={<QAReview />} />
          <Route path="chat" element={<Chat />} />
          <Route path="trends" element={<TrendAnalytics />} />
          <Route path="compare" element={<DatasetComparison />} />
          <Route path="history" element={<CurationHistory />} />
          <Route path="settings" element={<Settings />} />
        </Route>
      </Routes>
    </BrowserRouter>
  )
}

export default App
