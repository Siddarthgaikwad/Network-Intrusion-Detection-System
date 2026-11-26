import React, { useEffect, useState } from 'react'
import { X, Shield, Clock, Globe, Terminal, AlertTriangle } from 'lucide-react'
import { getEvent } from '../services/api'
import { SeverityBadge, StatusBadge, EventTypeBadge } from './Badges'

export function EventModal({ eventId, onClose }) {
  const [event, setEvent] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    if (!eventId) return
    getEvent(eventId).then(r => {
      setEvent(r.data)
      setLoading(false)
    }).catch(() => setLoading(false))
  }, [eventId])

  if (!eventId) return null

  return (
    <div className="modal-overlay" onClick={onClose} role="dialog" aria-modal="true">
      <div className="modal" onClick={e => e.stopPropagation()}>
        <div className="modal-header">
          <span className="modal-title">
            <Shield size={16} style={{ color: 'var(--accent)', marginRight: 8 }} />
            Security Event Details
          </span>
          <button className="modal-close" onClick={onClose} aria-label="Close">
            <X size={18} />
          </button>
        </div>
        <div className="modal-body">
          {loading && <div className="loading"><div className="spinner" /> Loading event...</div>}
          {!loading && !event && <div className="empty-state">Event not found.</div>}
          {!loading && event && <EventDetail event={event} />}
        </div>
      </div>
    </div>
  )
}

function EventDetail({ event }) {
  let meta = null
  try { meta = JSON.parse(event.metadata) } catch {}

  return (
    <div>
      {/* Header strip */}
      <div style={{
        display: 'flex', alignItems: 'center', gap: 12,
        marginBottom: 24, padding: '12px 16px',
        background: 'var(--bg-card)', borderRadius: 'var(--radius)',
        border: '1px solid var(--border)'
      }}>
        <SeverityBadge severity={event.severity} />
        <StatusBadge status={event.status} blocked={event.blocked} />
        <EventTypeBadge type={event.event_type} />
        <span className="mono text-sm text-muted" style={{ marginLeft: 'auto' }}>
          #{event.id}
        </span>
      </div>

      <div className="detail-grid" style={{ marginBottom: 20 }}>
        <div className="detail-row">
          <span className="detail-label"><Clock size={10} style={{ display: 'inline', marginRight: 3 }} />Timestamp</span>
          <span className="detail-value" style={{ fontSize: 12 }}>{event.timestamp?.replace('T', ' ').slice(0, 19)}</span>
        </div>
        <div className="detail-row">
          <span className="detail-label"><Globe size={10} style={{ display: 'inline', marginRight: 3 }} />Source IP</span>
          <span className="detail-value" style={{ color: 'var(--accent)' }}>{event.source_ip}</span>
        </div>
        <div className="detail-row">
          <span className="detail-label">Method</span>
          <span className="detail-value">{event.method}</span>
        </div>
        <div className="detail-row">
          <span className="detail-label">Endpoint</span>
          <span className="detail-value" style={{ color: 'var(--yellow)' }}>{event.endpoint}</span>
        </div>
        <div className="detail-row">
          <span className="detail-label">Severity</span>
          <span className="detail-value"><SeverityBadge severity={event.severity} /></span>
        </div>
        <div className="detail-row">
          <span className="detail-label">Status</span>
          <span className="detail-value"><StatusBadge status={event.status} blocked={event.blocked} /></span>
        </div>
        <div className="detail-row">
          <span className="detail-label">Request Count</span>
          <span className="detail-value">{event.request_count}</span>
        </div>
        <div className="detail-row">
          <span className="detail-label">Blocking Action</span>
          <span className="detail-value" style={{ color: event.blocked ? 'var(--red)' : 'var(--text-muted)' }}>
            {event.blocked ? '✓ IP Blocked (Simulation Mode)' : 'No action — monitoring'}
          </span>
        </div>
      </div>

      {/* Detection Reason */}
      <div style={{ marginBottom: 16 }}>
        <div className="detail-label" style={{ marginBottom: 6 }}>
          <AlertTriangle size={10} style={{ display: 'inline', marginRight: 3 }} />
          Detection Reason
        </div>
        <div style={{
          background: 'var(--bg-card)', border: '1px solid var(--border)',
          borderRadius: 'var(--radius-sm)', padding: '10px 14px',
          fontSize: 12, color: 'var(--text-secondary)', lineHeight: 1.7
        }}>
          {event.detection_reason?.split(' | ').map((r, i) => (
            <div key={i}>• {r}</div>
          ))}
        </div>
      </div>

      {/* User Agent */}
      {event.user_agent && (
        <div style={{ marginBottom: 16 }}>
          <div className="detail-label" style={{ marginBottom: 6 }}>
            <Terminal size={10} style={{ display: 'inline', marginRight: 3 }} />
            User Agent
          </div>
          <div className="mono" style={{
            fontSize: 11, color: 'var(--text-muted)',
            background: 'var(--bg-card)', padding: '8px 12px',
            borderRadius: 'var(--radius-sm)', border: '1px solid var(--border)',
            wordBreak: 'break-all'
          }}>
            {event.user_agent}
          </div>
        </div>
      )}

      {/* Request Metadata */}
      {meta && (
        <div>
          <div className="detail-label" style={{ marginBottom: 6 }}>Request Metadata</div>
          <pre style={{
            fontSize: 11, color: 'var(--text-muted)',
            background: 'var(--bg-card)', padding: '10px 12px',
            borderRadius: 'var(--radius-sm)', border: '1px solid var(--border)',
            overflow: 'auto', maxHeight: 160, fontFamily: 'var(--font-mono)'
          }}>
            {JSON.stringify(meta, null, 2)}
          </pre>
        </div>
      )}
    </div>
  )
}
