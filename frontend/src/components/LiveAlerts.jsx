import React from 'react'
import { useAlerts } from '../context/AlertContext'
import { X, AlertTriangle } from 'lucide-react'

export function LiveAlerts() {
  const { alerts, removeAlert } = useAlerts()

  if (alerts.length === 0) return null

  return (
    <div className="alert-container" role="region" aria-label="Live security alerts">
      {alerts.map((alert) => (
        <div
          key={alert._alertId}
          className={`alert ${alert.severity?.toLowerCase() || 'medium'}`}
        >
          <button
            className="alert-close"
            onClick={() => removeAlert(alert._alertId)}
            aria-label="Close alert"
          >
            <X size={14} />
          </button>
          <div className="alert-title">
            <AlertTriangle size={11} style={{ display: 'inline', marginRight: 4 }} />
            {alert.severity === 'CRITICAL' ? '🚨 CRITICAL INTRUSION' : '⚠ NEW INTRUSION DETECTED'}
          </div>
          <div className="alert-body">
            <strong>IP:</strong> {alert.source_ip}<br />
            <strong>Activity:</strong> {alert.method} {alert.endpoint}<br />
            <strong>Severity:</strong> {alert.severity}<br />
            <strong>Action:</strong> {alert.blocked ? '🔒 IP BLOCKED' : '📝 Logged & Monitored'}<br />
            <strong>Type:</strong> {alert.event_type?.replace(/_/g, ' ')}
          </div>
        </div>
      ))}
    </div>
  )
}
