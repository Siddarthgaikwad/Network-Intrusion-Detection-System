import React from 'react'
import { Server, Shield, Lock, Eye, Zap } from 'lucide-react'

const ENDPOINTS = [
  { path: '/', type: 'HONEYPOT_INTERACTION', desc: 'Fake corporate portal landing page' },
  { path: '/login', type: 'AUTH_PROBE', desc: 'Decoy authentication endpoint' },
  { path: '/admin', type: 'ADMIN_PROBE', desc: 'Fake admin control panel' },
  { path: '/dashboard', type: 'HONEYPOT_INTERACTION', desc: 'Fake analytics dashboard' },
  { path: '/api/users', type: 'DATA_EXFIL_PROBE', desc: 'Fake user enumeration endpoint' },
  { path: '/api/config', type: 'CONFIG_PROBE', desc: 'Fake server configuration' },
  { path: '/api/servers', type: 'RECON_PROBE', desc: 'Fake server list' },
  { path: '/api/logs', type: 'LOG_PROBE', desc: 'Fake system logs' },
  { path: '/api/keys', type: 'CREDENTIAL_PROBE', desc: 'Fake API key vault' },
  { path: '/robots.txt', type: 'HONEYPOT_INTERACTION', desc: 'Attractive to crawlers, lists forbidden paths' },
  { path: '/.env', type: 'CREDENTIAL_PROBE', desc: 'Fake environment file' },
  { path: '/backup', type: 'SENSITIVE_PROBE', desc: 'Fake backup portal' },
  { path: '/wp-admin', type: 'CMS_PROBE', desc: 'WordPress admin decoy' },
]

const TYPE_COLORS = {
  HONEYPOT_INTERACTION: 'var(--accent)',
  AUTH_PROBE: 'var(--yellow)',
  ADMIN_PROBE: 'var(--orange)',
  DATA_EXFIL_PROBE: 'var(--red)',
  CONFIG_PROBE: 'var(--red)',
  RECON_PROBE: 'var(--purple)',
  CREDENTIAL_PROBE: 'var(--red)',
  LOG_PROBE: 'var(--text-secondary)',
  SENSITIVE_PROBE: 'var(--orange)',
  CMS_PROBE: 'var(--purple)',
}

export default function HoneypotPage() {
  return (
    <div className="page">
      <div className="page-header">
        <h2 className="page-title">Honeypot Configuration</h2>
        <p className="page-subtitle">Decoy service status and endpoint inventory</p>
      </div>

      {/* Status */}
      <div className="grid-3 mb-6">
        <StatusCard icon={<Server size={18} />} label="Honeypot Server" value="ACTIVE" port="8080" color="var(--green)" />
        <StatusCard icon={<Eye size={18} />} label="Detection Mode" value="SIGNATURE-FREE" color="var(--accent)" />
        <StatusCard icon={<Lock size={18} />} label="Blocking Mode" value="SIMULATION" color="var(--yellow)" />
      </div>

      {/* Warning */}
      <div style={{
        background: 'rgba(255,215,0,0.06)',
        border: '1px solid rgba(255,215,0,0.3)',
        borderRadius: 'var(--radius)', padding: '14px 18px', marginBottom: 24,
        fontSize: 13, color: 'var(--yellow)', lineHeight: 1.6
      }}>
        ⚠ <strong>Safety Notice:</strong> All honeypot endpoints serve <strong>completely fake data</strong>.
        No real credentials, system info, or personal data is exposed.
        The honeypot runs in an isolated process on port 8080.
        Detection is signature-independent — any interaction is treated as suspicious.
      </div>

      {/* Endpoint table */}
      <div className="card">
        <div className="card-header">
          <span className="card-title"><Zap size={14} />Decoy Endpoints ({ENDPOINTS.length})</span>
          <span style={{ fontSize: 11, color: 'var(--text-muted)' }}>All on port :8080</span>
        </div>
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Endpoint</th>
                <th>Methods</th>
                <th>Event Type Triggered</th>
                <th>Description</th>
              </tr>
            </thead>
            <tbody>
              {ENDPOINTS.map(ep => (
                <tr key={ep.path}>
                  <td className="mono" style={{ fontSize: 12, color: 'var(--yellow)' }}>{ep.path}</td>
                  <td>
                    {ep.path === '/login'
                      ? <><span className="badge badge-low" style={{ marginRight: 4 }}>GET</span><span className="badge badge-medium">POST</span></>
                      : <span className="badge badge-low">GET</span>
                    }
                  </td>
                  <td>
                    <span style={{
                      fontSize: 11, padding: '2px 8px',
                      background: `${TYPE_COLORS[ep.type]}20`,
                      border: `1px solid ${TYPE_COLORS[ep.type]}40`,
                      color: TYPE_COLORS[ep.type], borderRadius: 4
                    }}>
                      {ep.type.replace(/_/g, ' ')}
                    </span>
                  </td>
                  <td style={{ fontSize: 12, color: 'var(--text-secondary)' }}>{ep.desc}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Detection explanation */}
      <div className="card mt-4">
        <div className="card-header">
          <span className="card-title"><Shield size={14} />Detection Logic (Signature-Independent)</span>
        </div>
        <div className="card-body">
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16 }}>
            {[
              { rule: 'Any honeypot interaction', result: 'MEDIUM (base)', color: 'var(--sev-medium)' },
              { rule: 'Sensitive endpoint access (/api/config, /.env)', result: '+3 severity score → HIGH', color: 'var(--sev-high)' },
              { rule: 'Authentication probing (/login)', result: '+2 severity score', color: 'var(--sev-high)' },
              { rule: 'Credential/config probing', result: '+3 severity score → HIGH', color: 'var(--sev-high)' },
              { rule: 'Repeated requests (5+)', result: '+2 severity score', color: 'var(--sev-high)' },
              { rule: 'High frequency requests (10+)', result: '+4 severity → CRITICAL', color: 'var(--sev-critical)' },
              { rule: 'Multi-endpoint recon (3+ endpoints)', result: '+3 severity → CRITICAL', color: 'var(--sev-critical)' },
              { rule: 'CRITICAL severity OR threshold exceeded', result: 'IP BLOCKED', color: 'var(--red)' },
            ].map((item, i) => (
              <div key={i} style={{
                background: 'var(--bg-elevated)', borderRadius: 'var(--radius-sm)',
                padding: '10px 14px', border: '1px solid var(--border)'
              }}>
                <div style={{ fontSize: 12, color: 'var(--text-secondary)', marginBottom: 4 }}>IF: {item.rule}</div>
                <div style={{ fontSize: 12, fontWeight: 600, color: item.color }}>→ {item.result}</div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}

function StatusCard({ icon, label, value, port, color }) {
  return (
    <div className="card">
      <div className="card-body" style={{ display: 'flex', alignItems: 'center', gap: 14 }}>
        <div style={{
          width: 44, height: 44, background: `${color}20`,
          borderRadius: 'var(--radius-sm)', display: 'flex', alignItems: 'center', justifyContent: 'center',
          color, flexShrink: 0
        }}>
          {icon}
        </div>
        <div>
          <div style={{ fontSize: 11, color: 'var(--text-muted)', marginBottom: 4 }}>{label}</div>
          <div style={{ fontSize: 16, fontWeight: 700, color, fontFamily: 'var(--font-mono)' }}>{value}</div>
          {port && <div style={{ fontSize: 10, color: 'var(--text-muted)' }}>Port :{port}</div>}
        </div>
      </div>
    </div>
  )
}
