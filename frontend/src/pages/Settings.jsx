import React, { useState } from 'react'
import { Settings, Shield, Database, Download, Trash2 } from 'lucide-react'
import { clearEvents, clearBlockedIPs, exportEvents } from '../services/api'

export default function SettingsPage() {
  const [msg, setMsg] = useState('')

  const flash = (m) => { setMsg(m); setTimeout(() => setMsg(''), 3000) }

  const handleClearEvents = async () => {
    if (!window.confirm('Clear all security events?')) return
    await clearEvents(); flash('✓ All events cleared.')
  }
  const handleClearBlocked = async () => {
    if (!window.confirm('Unblock all IPs?')) return
    await clearBlockedIPs(); flash('✓ All blocked IPs cleared.')
  }
  const handleExport = async (fmt) => {
    const r = await exportEvents(fmt)
    const url = URL.createObjectURL(r.data)
    const a = document.createElement('a')
    a.href = url; a.download = `security_events.${fmt}`; a.click()
    URL.revokeObjectURL(url)
    flash(`✓ Exported as ${fmt.toUpperCase()}`)
  }

  return (
    <div className="page">
      <div className="page-header">
        <h2 className="page-title">Settings & Admin Controls</h2>
        <p className="page-subtitle">Local administrator controls for the academic demo environment</p>
      </div>

      {msg && (
        <div style={{
          background: 'var(--green-bg)', border: '1px solid var(--green-dim)',
          borderRadius: 'var(--radius)', padding: '10px 16px',
          marginBottom: 16, color: 'var(--green)', fontSize: 13
        }}>{msg}</div>
      )}

      <div className="grid-2">
        {/* Data management */}
        <div className="card">
          <div className="card-header">
            <span className="card-title"><Database size={14} />Data Management</span>
          </div>
          <div className="card-body" style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
            <div style={{ fontSize: 12, color: 'var(--text-muted)', lineHeight: 1.6 }}>
              Manage the local SQLite database. These actions are irreversible.
            </div>
            <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
              <button className="btn btn-danger" onClick={handleClearEvents} id="settings-clear-events">
                <Trash2 size={14} /> Clear All Security Events
              </button>
              <button className="btn btn-danger" onClick={handleClearBlocked} id="settings-clear-blocked">
                <Trash2 size={14} /> Clear All Blocked IPs
              </button>
            </div>
          </div>
        </div>

        {/* Export */}
        <div className="card">
          <div className="card-header">
            <span className="card-title"><Download size={14} />Export Logs</span>
          </div>
          <div className="card-body" style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
            <div style={{ fontSize: 12, color: 'var(--text-muted)', lineHeight: 1.6 }}>
              Export all security event logs to CSV or JSON format for analysis.
            </div>
            <div style={{ display: 'flex', gap: 8 }}>
              <button className="btn btn-ghost" onClick={() => handleExport('csv')} id="settings-export-csv">
                <Download size={14} /> Export CSV
              </button>
              <button className="btn btn-ghost" onClick={() => handleExport('json')} id="settings-export-json">
                <Download size={14} /> Export JSON
              </button>
            </div>
          </div>
        </div>

        {/* System info */}
        <div className="card">
          <div className="card-header">
            <span className="card-title"><Settings size={14} />System Configuration</span>
          </div>
          <div className="card-body">
            <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
              {[
                { label: 'Backend API', value: 'http://localhost:8000' },
                { label: 'Honeypot Server', value: 'http://localhost:8080' },
                { label: 'Frontend', value: 'http://localhost:5173' },
                { label: 'Database', value: 'SQLite (honeypot.db)' },
                { label: 'Blocking Mode', value: 'simulation' },
                { label: 'Block Duration', value: '60 minutes' },
                { label: 'Block Threshold', value: '3 requests' },
              ].map(({ label, value }) => (
                <div key={label} style={{ display: 'flex', justifyContent: 'space-between', fontSize: 12 }}>
                  <span style={{ color: 'var(--text-muted)' }}>{label}</span>
                  <span className="mono" style={{ color: 'var(--accent)' }}>{value}</span>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Safety notice */}
        <div className="card">
          <div className="card-header">
            <span className="card-title"><Shield size={14} />Safety & Scope</span>
          </div>
          <div className="card-body">
            <div style={{ fontSize: 12, color: 'var(--text-secondary)', lineHeight: 1.8 }}>
              <div>✅ <strong>Safe for academic demo</strong></div>
              <div>✅ Blocking: simulation mode only</div>
              <div>✅ All honeypot data is completely fake</div>
              <div>✅ No real credentials or system data exposed</div>
              <div>✅ No external network scanning</div>
              <div>✅ Simulator restricted to localhost/private IPs</div>
              <div style={{ marginTop: 12, color: 'var(--red)' }}>
                ⛔ Do not test against public internet IPs<br />
                ⛔ Do not enable firewall mode on public networks
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
