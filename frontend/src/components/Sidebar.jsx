import React, { useState, useEffect } from 'react'
import { NavLink, useNavigate, useLocation } from 'react-router-dom'
import {
  LayoutDashboard, Activity, Shield, Ban, Server,
  BarChart2, Settings, Zap, Wifi, Database
} from 'lucide-react'
import { getHealth } from '../services/api'

const NAV = [
  { path: '/', label: 'Dashboard', icon: LayoutDashboard },
  { path: '/events', label: 'Live Events', icon: Activity },
  { path: '/threats', label: 'Threats', icon: Shield },
  { path: '/blocked', label: 'Blocked IPs', icon: Ban },
  { path: '/honeypot', label: 'Honeypot', icon: Server },
  { path: '/analytics', label: 'Analytics', icon: BarChart2 },
  { path: '/settings', label: 'Settings', icon: Settings },
]

export function Sidebar({ liveCount = 0 }) {
  const [health, setHealth] = useState(null)
  const [time, setTime] = useState(new Date())
  const location = useLocation()

  useEffect(() => {
    const fetchHealth = async () => {
      try {
        const r = await getHealth()
        setHealth(r.data)
      } catch {
        setHealth(null)
      }
    }
    fetchHealth()
    const interval = setInterval(fetchHealth, 10000)
    return () => clearInterval(interval)
  }, [])

  useEffect(() => {
    const t = setInterval(() => setTime(new Date()), 1000)
    return () => clearInterval(t)
  }, [])

  const isOnline = !!health

  return (
    <nav className="sidebar" role="navigation" aria-label="Main navigation">
      {/* Logo */}
      <div className="sidebar-logo">
        <div className="sidebar-logo-icon">🛡</div>
        <div>
          <div className="sidebar-logo-text">NIDS</div>
          <div className="sidebar-logo-sub">Intrusion Detection</div>
        </div>
      </div>

      {/* Nav */}
      <div className="sidebar-nav">
        <div className="sidebar-section">Navigation</div>
        {NAV.map(({ path, label, icon: Icon }) => (
          <NavLink
            key={path}
            to={path}
            className={({ isActive }) => `sidebar-link${isActive ? ' active' : ''}`}
            end={path === '/'}
            id={`nav-${label.toLowerCase().replace(/\s+/g, '-')}`}
          >
            <Icon size={16} />
            {label}
            {label === 'Live Events' && liveCount > 0 && (
              <span className="sidebar-badge">{liveCount > 99 ? '99+' : liveCount}</span>
            )}
          </NavLink>
        ))}
      </div>

      {/* System status */}
      <div className="sidebar-status">
        <div className="sidebar-section" style={{ padding: '0 0 8px' }}>System Status</div>

        <StatusRow label="Backend" online={isOnline} />
        <StatusRow label="Honeypot" online={isOnline} />
        <StatusRow label="Detection" online={isOnline} />
        <StatusRow label="Blocking" online={isOnline} />
        <StatusRow label="Database" online={isOnline} />

        <div style={{
          fontSize: 10, color: 'var(--text-muted)',
          fontFamily: 'var(--font-mono)',
          marginTop: 8, paddingTop: 8,
          borderTop: '1px solid var(--border)'
        }}>
          {time.toLocaleTimeString()}
        </div>
      </div>
    </nav>
  )
}

function StatusRow({ label, online }) {
  return (
    <div className="status-row">
      <span className="status-label">{label}</span>
      <span className={`status-val ${online ? 'online' : 'offline'}`}>
        <span className={`status-dot ${online ? 'online' : 'offline'}`} />
        {online ? 'ACTIVE' : 'OFFLINE'}
      </span>
    </div>
  )
}
