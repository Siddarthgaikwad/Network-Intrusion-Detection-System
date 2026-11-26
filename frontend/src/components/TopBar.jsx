import React from 'react'

export function TopBar({ title = 'Network Intrusion Detection System' }) {
  const now = new Date()
  return (
    <header className="topbar" role="banner">
      <h1 className="topbar-title">{title}</h1>
      <div className="topbar-right">
        <div className="system-status-badge">
          <span style={{ fontSize: 8 }}>●</span>
          SYSTEM ONLINE
        </div>
        <div className="time-display">
          {now.toLocaleDateString()} {now.toLocaleTimeString()}
        </div>
      </div>
    </header>
  )
}
