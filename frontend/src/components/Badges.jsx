import React from 'react'

const SEVERITY_CLASS = {
  LOW: 'badge-low',
  MEDIUM: 'badge-medium',
  HIGH: 'badge-high',
  CRITICAL: 'badge-critical',
}

export function SeverityBadge({ severity }) {
  return (
    <span className={`badge ${SEVERITY_CLASS[severity] || 'badge-medium'}`}>
      {severity === 'CRITICAL' && '⚡ '}
      {severity}
    </span>
  )
}

export function StatusBadge({ status, blocked }) {
  if (blocked) return <span className="badge badge-blocked">🔒 BLOCKED</span>
  if (status === 'BLOCKED') return <span className="badge badge-blocked">🔒 BLOCKED</span>
  return <span className="badge badge-detected">⚠ DETECTED</span>
}

export function EventTypeBadge({ type }) {
  const labels = {
    HONEYPOT_INTERACTION: 'Honeypot',
    AUTH_PROBE: 'Auth Probe',
    ADMIN_PROBE: 'Admin Probe',
    DATA_EXFIL_PROBE: 'Data Exfil',
    CONFIG_PROBE: 'Config Probe',
    RECON_PROBE: 'Recon',
    CREDENTIAL_PROBE: 'Cred Probe',
    LOG_PROBE: 'Log Probe',
    SENSITIVE_PROBE: 'Sensitive',
    CMS_PROBE: 'CMS Probe',
  }
  return <span style={{ color: 'var(--text-secondary)', fontSize: '12px' }}>{labels[type] || type}</span>
}
