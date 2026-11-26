import React, { useState, useCallback } from 'react'
import { BrowserRouter, Routes, Route } from 'react-router-dom'
import { AlertProvider } from './context/AlertContext'
import { Sidebar } from './components/Sidebar'
import { TopBar } from './components/TopBar'
import { LiveAlerts } from './components/LiveAlerts'
import { useSSE } from './hooks/useSSE'

import Dashboard from './pages/Dashboard'
import Events from './pages/Events'
import Threats from './pages/Threats'
import BlockedIPs from './pages/BlockedIPs'
import Honeypot from './pages/Honeypot'
import Analytics from './pages/Analytics'
import Settings from './pages/Settings'
import IPDetail from './pages/IPDetail'

function AppInner() {
  const [liveCount, setLiveCount] = useState(0)

  const handleSSE = useCallback((evt) => {
    setLiveCount(c => c + 1)
  }, [])
  useSSE(handleSSE)

  return (
    <BrowserRouter>
      <div className="layout">
        <Sidebar liveCount={liveCount} />
        <div className="main">
          <TopBar />
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/events" element={<Events />} />
            <Route path="/threats" element={<Threats />} />
            <Route path="/blocked" element={<BlockedIPs />} />
            <Route path="/honeypot" element={<Honeypot />} />
            <Route path="/analytics" element={<Analytics />} />
            <Route path="/settings" element={<Settings />} />
            <Route path="/ip/:ip" element={<IPDetail />} />
          </Routes>
        </div>
      </div>
      <LiveAlerts />
    </BrowserRouter>
  )
}

export default function App() {
  return (
    <AlertProvider>
      <AppInner />
    </AlertProvider>
  )
}
