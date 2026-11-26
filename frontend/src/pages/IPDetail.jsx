import React, { useState, useEffect } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { Globe, Clock, Shield, ArrowLeft, Unlock } from 'lucide-react'
import { getIPDetail, getIPEvents, unblockIP } from '../services/api'
import { SeverityBadge, StatusBadge, EventTypeBadge } from '../components/Badges'
import { EventModal } from '../components/EventModal'

export default function IPDetailPage() {
  const { ip } = useParams()
  const navigate = useNavigate()
  const [detail, setDetail] = useState(null)
  const [events, setEvents] = useState([])
  const [loading, setLoading] = useState(true)
  const [selectedId, setSelectedId] = useState(null)

  useEffect(() => {
    Promise.all([getIPDetail(ip), getIPEvents(ip)])
      .then(([d, e]) => { setDetail(d.data); setEvents(e.data) })
      .catch(() => {})
      .finally(() => setLoading(false))
  }, [ip])

  const handleUnblock = async () => {
    await unblockIP(ip)
    const d = await getIPDetail(ip)
    setDetail(d.data)
  }

  if (loading) return <div className="loading"><div className="spinner" />Loading IP data...</div>
  if (!detail) return (
    <div className="page">
      <div className="empty-state">
        <div className="empty-state-icon">🔍</div>
        <div className="empty-state-text">No events found for IP: {ip}</div>
        <button className="btn btn-ghost" style={{ marginTop: 16 }} onClick={() => navigate(-1)}>← Back</button>
      </div>
    </div>
  )

  const sevColor = { CRITICAL: 'var(--red)', HIGH: 'var(--orange)', MEDIUM: 'var(--yellow)', LOW: 'var(--green)' }

  return (
    <div className="page">
      <div className="page-header">
        <button className="btn btn-ghost btn-sm" onClick={() => navigate(-1)} style={{ marginBottom: 16 }}>
          <ArrowLeft size={13} /> Back
        </button>
        <div className="flex justify-between items-center">
          <div>
            <h2 className="page-title flex items-center gap-2">
              <Globe size={20} style={{ color: 'var(--accent)' }} />
              <span className="mono">{ip}</span>
            </h2>
            <p className="page-subtitle">IP Investigation Report</p>
          </div>
          {detail.is_blocked && (
            <button className="btn btn-ghost" onClick={handleUnblock} id="ip-unblock-btn">
              <Unlock size={14} /> Unblock IP
            </button>
          )}
        </div>
      </div>

      {/* Status strip */}
      <div style={{
        background: detail.is_blocked ? 'rgba(255,61,61,0.08)' : 'rgba(0,212,255,0.05)',
        border: `1px solid ${detail.is_blocked ? 'rgba(255,61,61,0.3)' : 'var(--border)'}`,
        borderRadius: 'var(--radius)', padding: '14px 20px', marginBottom: 20,
        display: 'flex', alignItems: 'center', gap: 16, flexWrap: 'wrap'
      }}>
        <div style={{ fontSize: 13, fontWeight: 600, color: detail.is_blocked ? 'var(--red)' : 'var(--green)' }}>
          {detail.is_blocked ? '🔒 BLOCKED' : '👁 MONITORING'}
        </div>
        <div style={{ fontSize: 12, color: 'var(--text-muted)' }}>
          Max Severity: <SeverityBadge severity={detail.max_severity} />
        </div>
        <div style={{ fontSize: 12, color: 'var(--text-muted)', fontFamily: 'var(--font-mono)' }}>
          {detail.total_interactions} interactions · {detail.endpoint_count} unique endpoints
        </div>
        {detail.block_status && (
          <div style={{ fontSize: 12, color: 'var(--text-muted)' }}>
            Blocked at: {detail.block_status.blocked_at?.slice(0, 19).replace('T', ' ')}
          </div>
        )}
      </div>

      {/* Detail grid */}
      <div className="grid-2 mb-6">
        <div className="card">
          <div className="card-header">
            <span className="card-title"><Clock size={14} />Timeline</span>
          </div>
          <div className="card-body">
            <div className="detail-grid">
              <div className="detail-row">
                <span className="detail-label">First Seen</span>
                <span className="detail-value">{detail.first_seen?.slice(0, 19).replace('T', ' ')}</span>
              </div>
              <div className="detail-row">
                <span className="detail-label">Last Seen</span>
                <span className="detail-value">{detail.last_seen?.slice(0, 19).replace('T', ' ')}</span>
              </div>
              <div className="detail-row">
                <span className="detail-label">Total Interactions</span>
                <span className="detail-value" style={{ fontSize: 20, color: 'var(--accent)' }}>{detail.total_interactions}</span>
              </div>
              <div className="detail-row">
                <span className="detail-label">Unique Endpoints</span>
                <span className="detail-value" style={{ fontSize: 20, color: 'var(--yellow)' }}>{detail.endpoint_count}</span>
              </div>
            </div>
          </div>
        </div>

        <div className="card">
          <div className="card-header">
            <span className="card-title"><Shield size={14} />Endpoints Accessed</span>
          </div>
          <div className="card-body">
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6 }}>
              {detail.endpoints_accessed.map(ep => (
                <span key={ep} className="mono" style={{
                  fontSize: 11, padding: '3px 8px',
                  background: 'var(--bg-elevated)',
                  border: '1px solid var(--border)',
                  borderRadius: 4, color: 'var(--yellow)'
                }}>{ep}</span>
              ))}
            </div>
          </div>
        </div>
      </div>

      {/* Interaction history */}
      <div className="card">
        <div className="card-header">
          <span className="card-title"><Clock size={14} />Interaction History ({events.length})</span>
        </div>
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Time</th><th>Method</th><th>Endpoint</th>
                <th>Type</th><th>Severity</th><th>Status</th>
              </tr>
            </thead>
            <tbody>
              {events.map(ev => (
                <tr key={ev.id} onClick={() => setSelectedId(ev.id)} title="View details">
                  <td className="mono" style={{ fontSize: 11 }}>{ev.timestamp?.slice(0, 19).replace('T', ' ')}</td>
                  <td className="mono" style={{ fontSize: 11 }}>{ev.method}</td>
                  <td className="mono" style={{ fontSize: 11, color: 'var(--yellow)' }}>{ev.endpoint}</td>
                  <td><EventTypeBadge type={ev.event_type} /></td>
                  <td><SeverityBadge severity={ev.severity} /></td>
                  <td><StatusBadge status={ev.status} blocked={ev.blocked} /></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {selectedId && <EventModal eventId={selectedId} onClose={() => setSelectedId(null)} />}
    </div>
  )
}
