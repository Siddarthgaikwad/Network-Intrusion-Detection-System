import React, { useState, useEffect, useCallback } from 'react'
import { Activity, Filter, Download, Trash2, RefreshCw } from 'lucide-react'
import { getEvents, clearEvents, exportEvents } from '../services/api'
import { SeverityBadge, StatusBadge, EventTypeBadge } from '../components/Badges'
import { EventModal } from '../components/EventModal'
import { useSSE } from '../hooks/useSSE'

export default function EventsPage() {
  const [events, setEvents] = useState([])
  const [total, setTotal] = useState(0)
  const [loading, setLoading] = useState(true)
  const [page, setPage] = useState(0)
  const [severity, setSeverity] = useState('')
  const [blocked, setBlocked] = useState('')
  const [selectedId, setSelectedId] = useState(null)
  const LIMIT = 50

  const fetchEvents = useCallback(async () => {
    setLoading(true)
    const params = { skip: page * LIMIT, limit: LIMIT }
    if (severity) params.severity = severity
    if (blocked !== '') params.blocked = blocked === 'true'
    try {
      const r = await getEvents(params)
      setEvents(r.data.events)
      setTotal(r.data.total)
    } catch {}
    setLoading(false)
  }, [page, severity, blocked])

  useEffect(() => { fetchEvents() }, [fetchEvents])

  const handleSSE = useCallback(() => {
    if (page === 0) fetchEvents()
  }, [page, fetchEvents])
  useSSE(handleSSE)

  const handleExport = async (fmt) => {
    const r = await exportEvents(fmt)
    const url = URL.createObjectURL(r.data)
    const a = document.createElement('a')
    a.href = url
    a.download = `security_events.${fmt}`
    a.click()
    URL.revokeObjectURL(url)
  }

  const handleClear = async () => {
    if (!window.confirm('Clear all events? This cannot be undone.')) return
    await clearEvents()
    fetchEvents()
  }

  return (
    <div className="page">
      <div className="page-header flex justify-between items-center">
        <div>
          <h2 className="page-title">Live Events</h2>
          <p className="page-subtitle">All security events captured by the honeypot system</p>
        </div>
        <div style={{ display: 'flex', gap: 8 }}>
          <button className="btn btn-ghost btn-sm" onClick={fetchEvents} id="events-refresh">
            <RefreshCw size={13} /> Refresh
          </button>
          <button className="btn btn-ghost btn-sm" onClick={() => handleExport('csv')} id="export-csv">
            <Download size={13} /> CSV
          </button>
          <button className="btn btn-ghost btn-sm" onClick={() => handleExport('json')} id="export-json">
            <Download size={13} /> JSON
          </button>
          <button className="btn btn-danger btn-sm" onClick={handleClear} id="clear-events">
            <Trash2 size={13} /> Clear
          </button>
        </div>
      </div>

      {/* Filters */}
      <div className="card mb-4" style={{ padding: '14px 20px' }}>
        <div style={{ display: 'flex', gap: 12, alignItems: 'center', flexWrap: 'wrap' }}>
          <Filter size={14} style={{ color: 'var(--text-muted)' }} />
          <span style={{ fontSize: 12, color: 'var(--text-muted)' }}>Filter:</span>
          <select value={severity} onChange={e => { setSeverity(e.target.value); setPage(0) }} id="filter-severity">
            <option value="">All Severities</option>
            <option value="LOW">LOW</option>
            <option value="MEDIUM">MEDIUM</option>
            <option value="HIGH">HIGH</option>
            <option value="CRITICAL">CRITICAL</option>
          </select>
          <select value={blocked} onChange={e => { setBlocked(e.target.value); setPage(0) }} id="filter-blocked">
            <option value="">All Status</option>
            <option value="true">Blocked Only</option>
            <option value="false">Detected Only</option>
          </select>
          <span className="mono" style={{ fontSize: 11, color: 'var(--text-muted)', marginLeft: 'auto' }}>
            {total} total events
          </span>
        </div>
      </div>

      {/* Table */}
      <div className="card">
        <div className="table-wrap">
          {loading ? (
            <div className="loading"><div className="spinner" />Loading events...</div>
          ) : events.length === 0 ? (
            <div className="empty-state">
              <div className="empty-state-icon">📭</div>
              <div className="empty-state-text">No events found. Try running the simulator.</div>
            </div>
          ) : (
            <table>
              <thead>
                <tr>
                  <th>#</th>
                  <th>Time</th>
                  <th>IP Address</th>
                  <th>Method</th>
                  <th>Endpoint</th>
                  <th>Event Type</th>
                  <th>Severity</th>
                  <th>Status</th>
                  <th>Requests</th>
                </tr>
              </thead>
              <tbody>
                {events.map(ev => (
                  <tr key={ev.id} onClick={() => setSelectedId(ev.id)} title="Click to view details">
                    <td className="mono text-sm text-muted">#{ev.id}</td>
                    <td className="mono" style={{ fontSize: 11 }}>{ev.timestamp?.slice(0, 19).replace('T', ' ')}</td>
                    <td><span className="ip-link">{ev.source_ip}</span></td>
                    <td className="mono" style={{ fontSize: 11 }}>{ev.method}</td>
                    <td className="mono" style={{ fontSize: 11, color: 'var(--yellow)' }}>{ev.endpoint}</td>
                    <td><EventTypeBadge type={ev.event_type} /></td>
                    <td><SeverityBadge severity={ev.severity} /></td>
                    <td><StatusBadge status={ev.status} blocked={ev.blocked} /></td>
                    <td className="mono text-sm">{ev.request_count}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>

        {/* Pagination */}
        {total > LIMIT && (
          <div style={{ display: 'flex', justifyContent: 'center', gap: 8, padding: '12px' }}>
            <button className="btn btn-ghost btn-sm" onClick={() => setPage(p => Math.max(0, p - 1))} disabled={page === 0}>← Prev</button>
            <span style={{ fontSize: 12, color: 'var(--text-muted)', padding: '6px 12px' }}>
              Page {page + 1} of {Math.ceil(total / LIMIT)}
            </span>
            <button className="btn btn-ghost btn-sm" onClick={() => setPage(p => p + 1)} disabled={(page + 1) * LIMIT >= total}>Next →</button>
          </div>
        )}
      </div>

      {selectedId && <EventModal eventId={selectedId} onClose={() => setSelectedId(null)} />}
    </div>
  )
}
