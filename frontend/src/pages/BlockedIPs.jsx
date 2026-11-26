import React, { useState, useEffect, useCallback } from 'react'
import { Ban, RefreshCw, Unlock, Trash2, ChevronRight } from 'lucide-react'
import { getBlockedIPs, unblockIP, clearBlockedIPs } from '../services/api'
import { useNavigate } from 'react-router-dom'

export default function BlockedIPsPage() {
  const [ips, setIPs] = useState([])
  const [loading, setLoading] = useState(true)
  const [unblocking, setUnblocking] = useState(null)
  const navigate = useNavigate()

  const fetch = useCallback(async () => {
    setLoading(true)
    try { const r = await getBlockedIPs(); setIPs(r.data) }
    catch {}
    setLoading(false)
  }, [])

  useEffect(() => { fetch() }, [fetch])

  const handleUnblock = async (ip) => {
    setUnblocking(ip)
    try { await unblockIP(ip); await fetch() }
    catch {}
    setUnblocking(null)
  }

  const handleClear = async () => {
    if (!window.confirm('Clear ALL blocked IPs?')) return
    await clearBlockedIPs()
    fetch()
  }

  const active = ips.filter(i => i.status === 'ACTIVE')
  const inactive = ips.filter(i => i.status !== 'ACTIVE')

  return (
    <div className="page">
      <div className="page-header flex justify-between items-center">
        <div>
          <h2 className="page-title">Blocked IPs</h2>
          <p className="page-subtitle">IP addresses automatically blocked by the detection system</p>
        </div>
        <div style={{ display: 'flex', gap: 8 }}>
          <button className="btn btn-ghost btn-sm" onClick={fetch} id="blocked-refresh">
            <RefreshCw size={13} /> Refresh
          </button>
          <button className="btn btn-danger btn-sm" onClick={handleClear} id="clear-blocked">
            <Trash2 size={13} /> Clear All
          </button>
        </div>
      </div>

      {/* Summary */}
      <div style={{ display: 'flex', gap: 12, marginBottom: 20 }}>
        <div className="stat-card accent-red" style={{ flex: '0 0 160px', padding: '14px 16px' }}>
          <div className="stat-value" style={{ fontSize: 28 }}>{active.length}</div>
          <div className="stat-label">Active Blocks</div>
        </div>
        <div className="stat-card accent-blue" style={{ flex: '0 0 160px', padding: '14px 16px' }}>
          <div className="stat-value" style={{ fontSize: 28 }}>{ips.length}</div>
          <div className="stat-label">Total Ever Blocked</div>
        </div>
      </div>

      {/* Active blocks */}
      <div className="card mb-4">
        <div className="card-header">
          <span className="card-title"><Ban size={14} />Active Blocks ({active.length})</span>
        </div>
        <div className="table-wrap">
          {loading ? (
            <div className="loading"><div className="spinner" />Loading...</div>
          ) : active.length === 0 ? (
            <div className="empty-state">
              <div className="empty-state-icon">✅</div>
              <div className="empty-state-text">No IPs currently blocked.</div>
            </div>
          ) : (
            <table>
              <thead>
                <tr>
                  <th>IP Address</th><th>Blocked At</th><th>Reason</th>
                  <th>Expires At</th><th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {active.map(ip => (
                  <tr key={ip.ip_address}>
                    <td>
                      <span
                        className="ip-link"
                        onClick={() => navigate(`/ip/${ip.ip_address}`)}
                        id={`blocked-ip-${ip.ip_address.replace(/\./g, '-')}`}
                      >
                        {ip.ip_address}
                      </span>
                      <span className="badge badge-blocked" style={{ marginLeft: 8, fontSize: 9 }}>BLOCKED</span>
                    </td>
                    <td className="mono" style={{ fontSize: 11 }}>
                      {ip.blocked_at?.slice(0, 19).replace('T', ' ')}
                    </td>
                    <td style={{ fontSize: 12, color: 'var(--text-secondary)', maxWidth: 300, overflow: 'hidden', textOverflow: 'ellipsis' }}>
                      {ip.reason?.split(' | ')[0]}
                    </td>
                    <td className="mono" style={{ fontSize: 11, color: 'var(--text-muted)' }}>
                      {ip.expires_at?.slice(0, 19).replace('T', ' ') || '—'}
                    </td>
                    <td>
                      <div style={{ display: 'flex', gap: 6 }}>
                        <button
                          className="btn btn-ghost btn-sm"
                          onClick={() => handleUnblock(ip.ip_address)}
                          disabled={unblocking === ip.ip_address}
                          id={`unblock-${ip.ip_address.replace(/\./g, '-')}`}
                        >
                          <Unlock size={12} />
                          {unblocking === ip.ip_address ? 'Unblocking...' : 'Unblock'}
                        </button>
                        <button
                          className="btn btn-ghost btn-sm"
                          onClick={() => navigate(`/ip/${ip.ip_address}`)}
                        >
                          <ChevronRight size={12} />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      </div>

      {/* History */}
      {inactive.length > 0 && (
        <div className="card">
          <div className="card-header">
            <span className="card-title">Block History ({inactive.length})</span>
          </div>
          <div className="table-wrap">
            <table>
              <thead>
                <tr><th>IP Address</th><th>Status</th><th>Blocked At</th><th>Unblocked At</th></tr>
              </thead>
              <tbody>
                {inactive.map(ip => (
                  <tr key={ip.ip_address} onClick={() => navigate(`/ip/${ip.ip_address}`)} style={{ cursor: 'pointer' }}>
                    <td><span className="ip-link">{ip.ip_address}</span></td>
                    <td><span className="badge badge-inactive">{ip.status}</span></td>
                    <td className="mono" style={{ fontSize: 11 }}>{ip.blocked_at?.slice(0, 19).replace('T', ' ')}</td>
                    <td className="mono" style={{ fontSize: 11, color: 'var(--text-muted)' }}>
                      {ip.unblocked_at?.slice(0, 19).replace('T', ' ') || '—'}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  )
}
