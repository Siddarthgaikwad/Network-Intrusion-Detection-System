import React, { useState, useEffect, useCallback } from 'react'
import { BarChart2, RefreshCw } from 'lucide-react'
import {
  BarChart, Bar, AreaChart, Area, PieChart, Pie, Cell,
  XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer
} from 'recharts'
import { getDashboardStats, getTimeline } from '../services/api'

const SEV_COLORS = { LOW: '#22c55e', MEDIUM: '#ffd700', HIGH: '#ff8c00', CRITICAL: '#ff3d3d' }

export default function AnalyticsPage() {
  const [stats, setStats] = useState(null)
  const [timeline, setTimeline] = useState([])
  const [period, setPeriod] = useState('24h')
  const [loading, setLoading] = useState(true)

  const fetch = useCallback(async () => {
    setLoading(true)
    try {
      const [s, t] = await Promise.all([getDashboardStats(period), getTimeline(period)])
      setStats(s.data)
      setTimeline(t.data)
    } catch {}
    setLoading(false)
  }, [period])

  useEffect(() => { fetch() }, [fetch])

  const sevData = stats
    ? Object.entries(stats.severity_distribution || {}).map(([name, value]) => ({ name, value }))
    : []

  return (
    <div className="page">
      <div className="page-header flex justify-between items-center">
        <div>
          <h2 className="page-title">Analytics</h2>
          <p className="page-subtitle">Detailed security metrics and visualizations</p>
        </div>
        <div style={{ display: 'flex', gap: 8 }}>
          <select value={period} onChange={e => setPeriod(e.target.value)} id="analytics-period">
            <option value="15m">Last 15 min</option>
            <option value="1h">Last 1 hour</option>
            <option value="24h">Last 24 hours</option>
            <option value="all">All time</option>
          </select>
          <button className="btn btn-ghost btn-sm" onClick={fetch}><RefreshCw size={13} /></button>
        </div>
      </div>

      {loading ? (
        <div className="loading"><div className="spinner" />Loading analytics...</div>
      ) : (
        <>
          {/* Summary row */}
          <div className="stat-grid mb-6">
            {[
              { label: 'Total Events', value: stats?.total_events ?? 0, color: 'var(--accent)' },
              { label: 'Unique Attackers', value: stats?.unique_attacking_ips ?? 0, color: 'var(--purple)' },
              { label: 'Blocked IPs', value: stats?.blocked_ips ?? 0, color: 'var(--red)' },
              { label: 'Active Threats', value: stats?.active_threats ?? 0, color: 'var(--orange)' },
            ].map(({ label, value, color }) => (
              <div key={label} className="card" style={{ padding: '16px 20px' }}>
                <div className="mono" style={{ fontSize: 28, fontWeight: 800, color }}>{value}</div>
                <div style={{ fontSize: 11, color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.06em' }}>{label}</div>
              </div>
            ))}
          </div>

          {/* Timeline */}
          <div className="card mb-6">
            <div className="card-header">
              <span className="card-title"><BarChart2 size={14} />Events Timeline</span>
            </div>
            <div className="card-body">
              <div style={{ height: 260 }}>
                <ResponsiveContainer width="100%" height="100%">
                  <AreaChart data={timeline}>
                    <defs>
                      {Object.entries(SEV_COLORS).map(([key, color]) => (
                        <linearGradient key={key} id={`grad-${key}`} x1="0" y1="0" x2="0" y2="1">
                          <stop offset="5%" stopColor={color} stopOpacity={0.3} />
                          <stop offset="95%" stopColor={color} stopOpacity={0} />
                        </linearGradient>
                      ))}
                    </defs>
                    <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" />
                    <XAxis dataKey="time" tick={{ fill: 'var(--text-muted)', fontSize: 10 }} />
                    <YAxis tick={{ fill: 'var(--text-muted)', fontSize: 10 }} />
                    <Tooltip contentStyle={{ background: 'var(--bg-elevated)', border: '1px solid var(--border)', borderRadius: 8 }} />
                    <Legend formatter={v => <span style={{ color: 'var(--text-secondary)', fontSize: 11 }}>{v}</span>} />
                    <Area type="monotone" dataKey="CRITICAL" stroke={SEV_COLORS.CRITICAL} fill={`url(#grad-CRITICAL)`} strokeWidth={2} />
                    <Area type="monotone" dataKey="HIGH" stroke={SEV_COLORS.HIGH} fill={`url(#grad-HIGH)`} strokeWidth={2} />
                    <Area type="monotone" dataKey="MEDIUM" stroke={SEV_COLORS.MEDIUM} fill={`url(#grad-MEDIUM)`} strokeWidth={2} />
                    <Area type="monotone" dataKey="LOW" stroke={SEV_COLORS.LOW} fill={`url(#grad-LOW)`} strokeWidth={2} />
                  </AreaChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>

          <div className="grid-2 mb-6">
            {/* Severity pie */}
            <div className="card">
              <div className="card-header">
                <span className="card-title">Severity Breakdown</span>
              </div>
              <div className="card-body">
                {sevData.length === 0 ? (
                  <div className="empty-state"><div className="empty-state-icon">📊</div><div className="empty-state-text">No data</div></div>
                ) : (
                  <div style={{ height: 240 }}>
                    <ResponsiveContainer width="100%" height="100%">
                      <PieChart>
                        <Pie data={sevData} cx="50%" cy="50%" innerRadius={60} outerRadius={90} paddingAngle={4} dataKey="value" label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`} labelLine={false}>
                          {sevData.map(e => <Cell key={e.name} fill={SEV_COLORS[e.name] || '#8899bb'} />)}
                        </Pie>
                        <Tooltip contentStyle={{ background: 'var(--bg-elevated)', border: '1px solid var(--border)', borderRadius: 8 }} />
                      </PieChart>
                    </ResponsiveContainer>
                  </div>
                )}
              </div>
            </div>

            {/* Top IPs bar */}
            <div className="card">
              <div className="card-header">
                <span className="card-title">Top Attacking IPs</span>
              </div>
              <div className="card-body">
                {!stats?.top_attacking_ips?.length ? (
                  <div className="empty-state"><div className="empty-state-icon">🌐</div><div className="empty-state-text">No data</div></div>
                ) : (
                  <div style={{ height: 240 }}>
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart data={stats.top_attacking_ips} layout="vertical">
                        <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" />
                        <XAxis type="number" tick={{ fill: 'var(--text-muted)', fontSize: 10 }} />
                        <YAxis dataKey="ip" type="category" tick={{ fill: 'var(--accent)', fontSize: 10, fontFamily: 'var(--font-mono)' }} width={110} />
                        <Tooltip contentStyle={{ background: 'var(--bg-elevated)', border: '1px solid var(--border)', borderRadius: 8 }} />
                        <Bar dataKey="count" fill="var(--accent)" radius={[0, 4, 4, 0]} />
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                )}
              </div>
            </div>
          </div>

          {/* Top endpoints bar */}
          <div className="card">
            <div className="card-header">
              <span className="card-title">Most Targeted Honeypot Endpoints</span>
            </div>
            <div className="card-body">
              {!stats?.top_endpoints?.length ? (
                <div className="empty-state"><div className="empty-state-icon">🎯</div><div className="empty-state-text">No data</div></div>
              ) : (
                <div style={{ height: 220 }}>
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={stats.top_endpoints}>
                      <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" />
                      <XAxis dataKey="endpoint" tick={{ fill: 'var(--yellow)', fontSize: 10, fontFamily: 'var(--font-mono)' }} />
                      <YAxis tick={{ fill: 'var(--text-muted)', fontSize: 10 }} />
                      <Tooltip contentStyle={{ background: 'var(--bg-elevated)', border: '1px solid var(--border)', borderRadius: 8 }} />
                      <Bar dataKey="count" fill="var(--yellow)" radius={[4, 4, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              )}
            </div>
          </div>
        </>
      )}
    </div>
  )
}
