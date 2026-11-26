import React, { useState, useEffect, useCallback } from 'react'
import {
  Activity, Shield, Ban, Zap,
  TrendingUp, RefreshCw, Globe
} from 'lucide-react'
import {
  AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip,
  ResponsiveContainer, PieChart, Pie, Cell, BarChart, Bar, Legend
} from 'recharts'
import { getDashboardStats, getRecentEvents, getTimeline } from '../services/api'
import { useSSE } from '../hooks/useSSE'
import { SeverityBadge, StatusBadge, EventTypeBadge } from '../components/Badges'
import { EventModal } from '../components/EventModal'

const SEV_COLORS = { LOW: '#22c55e', MEDIUM: '#ffd700', HIGH: '#ff8c00', CRITICAL: '#ff3d3d' }

export default function DashboardPage() {
  const [stats, setStats] = useState(null)
  const [events, setEvents] = useState([])
  const [timeline, setTimeline] = useState([])
  const [period, setPeriod] = useState('all')
  const [loading, setLoading] = useState(true)
  const [selectedEvent, setSelectedEvent] = useState(null)

  const fetchData = useCallback(async () => {
    try {
      const [s, e, t] = await Promise.all([
        getDashboardStats(period),
        getRecentEvents(20),
        getTimeline('1h'),
      ])
      setStats(s.data)
      setEvents(e.data)
      setTimeline(t.data)
      setLoading(false)
    } catch { setLoading(false) }
  }, [period])

  useEffect(() => { fetchData() }, [fetchData])

  // Auto-refresh every 10s
  useEffect(() => {
    const t = setInterval(fetchData, 10000)
    return () => clearInterval(t)
  }, [fetchData])

  // SSE live updates
  const handleSSE = useCallback((evt) => {
    setEvents(prev => [evt, ...prev.slice(0, 19)])
    fetchData()
  }, [fetchData])
  useSSE(handleSSE)

  const sevData = stats
    ? Object.entries(stats.severity_distribution || {}).map(([name, value]) => ({ name, value }))
    : []

  return (
    <div className="page">
      <div className="page-header flex justify-between items-center">
        <div>
          <h2 className="page-title">Security Dashboard</h2>
          <p className="page-subtitle">Real-time honeypot monitoring and intrusion detection</p>
        </div>
        <div style={{ display: 'flex', gap: 8, alignItems: 'center' }}>
          <select value={period} onChange={e => setPeriod(e.target.value)} id="period-select">
            <option value="15m">Last 15 min</option>
            <option value="1h">Last 1 hour</option>
            <option value="24h">Last 24 hours</option>
            <option value="all">All time</option>
          </select>
          <button className="btn btn-ghost btn-sm" onClick={fetchData} id="refresh-btn">
            <RefreshCw size={14} /> Refresh
          </button>
        </div>
      </div>

      {/* Stat cards */}
      <div className="stat-grid">
        <StatCard
          label="Total Events"
          value={stats?.total_events ?? 0}
          icon={<Activity size={20} color="var(--accent)" />}
          iconBg="var(--accent-glow)"
          accent="accent-blue"
        />
        <StatCard
          label="Active Threats"
          value={stats?.active_threats ?? 0}
          icon={<Shield size={20} color="var(--red)" />}
          iconBg="var(--red-bg)"
          accent="accent-red"
        />
        <StatCard
          label="Blocked IPs"
          value={stats?.blocked_ips ?? 0}
          icon={<Ban size={20} color="var(--orange)" />}
          iconBg="var(--orange-bg)"
          accent="accent-orange"
        />
        <StatCard
          label="Honeypot Hits"
          value={stats?.honeypot_interactions ?? 0}
          icon={<Zap size={20} color="var(--green)" />}
          iconBg="var(--green-bg)"
          accent="accent-green"
        />
        <StatCard
          label="Unique Attackers"
          value={stats?.unique_attacking_ips ?? 0}
          icon={<Globe size={20} color="var(--purple)" />}
          iconBg="var(--purple-bg)"
          accent="accent-purple"
        />
      </div>

      {/* Charts row */}
      <div className="grid-2 mb-6">
        {/* Timeline */}
        <div className="card">
          <div className="card-header">
            <span className="card-title"><TrendingUp size={14} />Events Over Time</span>
          </div>
          <div className="card-body">
            <div className="chart-container" style={{ height: 200 }}>
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={timeline}>
                  <defs>
                    <linearGradient id="colorTotal" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="var(--accent)" stopOpacity={0.3} />
                      <stop offset="95%" stopColor="var(--accent)" stopOpacity={0} />
                    </linearGradient>
                  </defs>
                  <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" />
                  <XAxis dataKey="time" tick={{ fill: 'var(--text-muted)', fontSize: 10 }} />
                  <YAxis tick={{ fill: 'var(--text-muted)', fontSize: 10 }} />
                  <Tooltip
                    contentStyle={{ background: 'var(--bg-elevated)', border: '1px solid var(--border)', borderRadius: 8 }}
                    labelStyle={{ color: 'var(--text-primary)' }}
                    itemStyle={{ color: 'var(--text-secondary)' }}
                  />
                  <Area type="monotone" dataKey="total" stroke="var(--accent)" fill="url(#colorTotal)" strokeWidth={2} />
                </AreaChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>

        {/* Severity pie */}
        <div className="card">
          <div className="card-header">
            <span className="card-title"><Shield size={14} />Severity Distribution</span>
          </div>
          <div className="card-body">
            {sevData.length === 0 ? (
              <div className="empty-state" style={{ padding: '32px 0' }}>
                <div className="empty-state-icon">📊</div>
                <div className="empty-state-text">No events yet</div>
              </div>
            ) : (
              <div className="chart-container" style={{ height: 200 }}>
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie
                      data={sevData}
                      cx="50%"
                      cy="50%"
                      innerRadius={55}
                      outerRadius={80}
                      paddingAngle={4}
                      dataKey="value"
                    >
                      {sevData.map((entry) => (
                        <Cell key={entry.name} fill={SEV_COLORS[entry.name] || '#8899bb'} />
                      ))}
                    </Pie>
                    <Tooltip
                      contentStyle={{ background: 'var(--bg-elevated)', border: '1px solid var(--border)', borderRadius: 8 }}
                    />
                    <Legend
                      formatter={(v) => <span style={{ color: 'var(--text-secondary)', fontSize: 11 }}>{v}</span>}
                    />
                  </PieChart>
                </ResponsiveContainer>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Top IPs + Endpoints row */}
      <div className="grid-2 mb-6">
        <div className="card">
          <div className="card-header">
            <span className="card-title"><Globe size={14} />Top Attacking IPs</span>
          </div>
          <div className="card-body">
            {!stats?.top_attacking_ips?.length ? (
              <div className="empty-state" style={{ padding: '20px 0' }}><div className="empty-state-icon">🌐</div><div className="empty-state-text">No data</div></div>
            ) : (
              <div style={{ height: 180 }}>
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={stats.top_attacking_ips.slice(0, 8)} layout="vertical">
                    <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" />
                    <XAxis type="number" tick={{ fill: 'var(--text-muted)', fontSize: 10 }} />
                    <YAxis dataKey="ip" type="category" tick={{ fill: 'var(--accent)', fontSize: 10, fontFamily: 'var(--font-mono)' }} width={110} />
                    <Tooltip
                      contentStyle={{ background: 'var(--bg-elevated)', border: '1px solid var(--border)', borderRadius: 8 }}
                    />
                    <Bar dataKey="count" fill="var(--accent)" radius={[0, 3, 3, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            )}
          </div>
        </div>

        <div className="card">
          <div className="card-header">
            <span className="card-title"><Zap size={14} />Top Targeted Endpoints</span>
          </div>
          <div className="card-body">
            {!stats?.top_endpoints?.length ? (
              <div className="empty-state" style={{ padding: '20px 0' }}><div className="empty-state-icon">🎯</div><div className="empty-state-text">No data</div></div>
            ) : (
              <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
                {stats.top_endpoints.slice(0, 6).map(ep => (
                  <div key={ep.endpoint} style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                    <span className="mono" style={{ fontSize: 12, color: 'var(--yellow)' }}>{ep.endpoint}</span>
                    <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                      <div style={{
                        width: 80, height: 6, background: 'var(--bg-elevated)',
                        borderRadius: 3, overflow: 'hidden'
                      }}>
                        <div style={{
                          height: '100%',
                          width: `${Math.min(100, (ep.count / (stats.top_endpoints[0]?.count || 1)) * 100)}%`,
                          background: 'var(--accent)', borderRadius: 3
                        }} />
                      </div>
                      <span className="mono" style={{ fontSize: 11, color: 'var(--text-muted)', minWidth: 24 }}>{ep.count}</span>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Recent events table */}
      <div className="card">
        <div className="card-header">
          <span className="card-title"><Activity size={14} />Recent Events (Live)</span>
          <span className="mono" style={{ fontSize: 11, color: 'var(--text-muted)' }}>
            Auto-refreshes every 10s
          </span>
        </div>
        <div className="table-wrap">
          {loading ? (
            <div className="loading"><div className="spinner" /> Loading...</div>
          ) : events.length === 0 ? (
            <div className="empty-state">
              <div className="empty-state-icon">🕵️</div>
              <div className="empty-state-text">No events yet. Run the simulator to see live data.</div>
            </div>
          ) : (
            <table>
              <thead>
                <tr>
                  <th>Time</th>
                  <th>IP Address</th>
                  <th>Method</th>
                  <th>Endpoint</th>
                  <th>Type</th>
                  <th>Severity</th>
                  <th>Status</th>
                </tr>
              </thead>
              <tbody>
                {events.map(ev => (
                  <tr key={ev.id} onClick={() => setSelectedEvent(ev.id)} title="Click for details">
                    <td className="mono" style={{ fontSize: 11 }}>
                      {ev.timestamp?.slice(11, 19) || '—'}
                    </td>
                    <td>
                      <span className="ip-link">{ev.source_ip}</span>
                    </td>
                    <td>
                      <span className="mono" style={{ fontSize: 11 }}>{ev.method}</span>
                    </td>
                    <td className="mono" style={{ fontSize: 11, color: 'var(--yellow)' }}>
                      {ev.endpoint}
                    </td>
                    <td><EventTypeBadge type={ev.event_type} /></td>
                    <td><SeverityBadge severity={ev.severity} /></td>
                    <td><StatusBadge status={ev.status} blocked={ev.blocked} /></td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      </div>

      {selectedEvent && (
        <EventModal eventId={selectedEvent} onClose={() => setSelectedEvent(null)} />
      )}
    </div>
  )
}

function StatCard({ label, value, icon, iconBg, accent }) {
  return (
    <div className={`stat-card ${accent}`}>
      <div className="stat-icon" style={{ background: iconBg }}>{icon}</div>
      <div className="stat-value">{value.toLocaleString()}</div>
      <div className="stat-label">{label}</div>
    </div>
  )
}
