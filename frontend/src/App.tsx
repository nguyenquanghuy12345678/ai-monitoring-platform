import { Routes, Route, Navigate } from 'react-router-dom'
import Layout from './components/Layout'
import Dashboard from './pages/Dashboard'
import AnomalyDetection from './pages/AnomalyDetection'
import Predictions from './pages/Predictions'
import DataSources from './pages/DataSources'
import Models from './pages/Models'
import Alerts from './pages/Alerts'
import Settings from './pages/Settings'

function App() {
  return (
    <Layout>
      <Routes>
        <Route path="/" element={<Navigate to="/dashboard" replace />} />
        <Route path="/dashboard" element={<Dashboard />} />
        <Route path="/anomalies" element={<AnomalyDetection />} />
        <Route path="/predictions" element={<Predictions />} />
        <Route path="/data-sources" element={<DataSources />} />
        <Route path="/models" element={<Models />} />
        <Route path="/alerts" element={<Alerts />} />
        <Route path="/settings" element={<Settings />} />
      </Routes>
    </Layout>
  )
}

export default App
