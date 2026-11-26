import React, { useState, useEffect, useCallback } from 'react'
import { Shield, RefreshCw } from 'lucide-react'
import { getEvents } from '../services/api'
import { SeverityBadge, StatusBadge } from '../components/Badges'
import { EventModal } from '../components/EventModal'
import { useSSE } from '../hooks/useSSE'

export default function ThreatsPage() {
  const [events, setEvents] = useState([])
  const [loading, setLoading] = useState(true)
  const [selectedId, setSelectedId] = useState(null)

  const fetchThreats = useCallback(async () => {
    setLoading(true)
    try {
      const r = await getEvents({ severity: 'HIGH', limit: 100 })
      const critR = await getEvents({ severity: 'CRITICAL', limit: 100 })
      const combined = [...critR.data.events, ...r.data.events]
      combined.sort((a, b) => new Date(b.timestamp) - new Date(a.timestamp))
      setEvents(combined)
    } catch {}
    setLoading(false)
  }, [])

  useEffect(() => { fetchThreats() }, [fetchThreats])
  useSSE(useCallback(() => fetchThreats(), [fetchThreats]))

  return (
    <div className="page">
      <div className="page-header flex justify-between items-center">
        <div>
          <h2 className="page-title">Active Threats</h2>
          <p className="page-subtitle">HIGH and CRITICAL severity events requiring attention</p>
        </div>
        <button className="btn btn-ghost btn-sm" onClick={fetchThreats} id="threats-refresh">
          <RefreshCw size={13} /> Refresh
        </button>
      </div>

      {events.length > 0 && (
        <div style={{
          display: 'flex', gap: 10, marginBottom: 20, flexWrap: 'wrap'
        }}>
          <div style={{
            background: 'rgba(255,61,61,0.1)', border: '1px solid rgba(255,61,61,0.3)',
            borderRadius: 8, padding: '10px 16px', textAlign: 'center', minWidth: 100
          }}>
            <div className="mono" style={{ fontSize: 24, fontWeight: 800, color: 'var(--red)' }}>
              {events.filter(e => e.severity === 'CRITICAL').length}
            </div>
            <div style={{ fontSize: 11, color: 'var(--text-muted)' }}>CRITICAL</div>
          </div>
          <div style={{
            background: 'rgba(255,140,0,0.1)', border: '1px solid rgba(255,140,0,0.3)',
            borderRadius: 8, padding: '10px 16px', textAlign: 'center', minWidth: 100
          }}>
            <div className="mono" style={{ fontSize: 24, fontWeight: 800, color: 'var(--orange)' }}>
              {events.filter(e => e.severity === 'HIGH').length}
            </div>
            <div style={{ fontSize: 11, color: 'var(--text-muted)' }}>HIGH</div>
          </div>
          <div style={{
            background: 'rgba(255,61,61,0.1)', border: '1px solid rgba(255,61,61,0.3)',
            borderRadius: 8, padding: '10px 16px', textAlign: 'center', minWidth: 100
          }}>
            <div className="mono" style={{ fontSize: 24, fontWeight: 800, color: 'var(--orange)' }}>
              {events.filter(e => e.blocked).length}
            </div>
            <div style={{ fontSize: 11, color: 'var(--text-muted)' }}>BLOCKED</div>
          </div>
        </div>
      )}

      <div className="card">
        <div className="table-wrap">
          {loading ? (
            <div className="loading"><div className="spinner" />Loading threats...</div>
          ) : events.length === 0 ? (
            <div className="empty-state">
              <div className="empty-state-icon">✅</div>
              <div className="empty-state-text">No high/critical threats detected. System is quiet.</div>
            </div>
          ) : (
            <table>
              <thead>
                <tr>
                  <th>#</th><th>Time</th><th>IP</th><th>Method</th>
                  <th>Endpoint</th><th>Severity</th><th>Status</th><th>Count</th>
                </tr>
              </thead>
              <tbody>
                {events.map(ev => (
                  <tr key={ev.id} onClick={() => setSelectedId(ev.id)}>
                    <td className="mono text-sm text-muted">#{ev.id}</td>
                    <td className="mono" style={{ fontSize: 11 }}>{ev.timestamp?.slice(11, 19)}</td>
                    <td><span className="ip-link">{ev.source_ip}</span></td>
                    <td className="mono" style={{ fontSize: 11 }}>{ev.method}</td>
                    <td className="mono" style={{ fontSize: 11, color: 'var(--yellow)' }}>{ev.endpoint}</td>
                    <td><SeverityBadge severity={ev.severity} /></td>
                    <td><StatusBadge status={ev.status} blocked={ev.blocked} /></td>
                    <td className="mono text-sm">{ev.request_count}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      </div>
      {selectedId && <EventModal eventId={selectedId} onClose={() => setSelectedId(null)} />}
    </div>
  )
}
