import { useEffect, useRef } from 'react'
import { SSE_URL } from '../services/api'
import { useAlerts } from '../context/AlertContext'

/**
 * Connects to the SSE stream and fires onEvent() for each real security event.
 * Also triggers the alert notification system for HIGH/CRITICAL events.
 */
export function useSSE(onEvent) {
  const { addAlert } = useAlerts()
  const esRef = useRef(null)

  useEffect(() => {
    let retryTimeout = null
    let active = true

    function connect() {
      if (!active) return
      const es = new EventSource(SSE_URL)
      esRef.current = es

      es.onmessage = (e) => {
        try {
          const data = JSON.parse(e.data)
          if (data.type === 'heartbeat' || data.type === 'connected') return
          onEvent(data)
          // Show alert for HIGH and CRITICAL
          if (data.severity === 'HIGH' || data.severity === 'CRITICAL') {
            addAlert(data)
          }
        } catch {}
      }

      es.onerror = () => {
        es.close()
        esRef.current = null
        if (active) {
          retryTimeout = setTimeout(connect, 5000) // retry in 5s
        }
      }
    }

    connect()
    return () => {
      active = false
      clearTimeout(retryTimeout)
      if (esRef.current) {
        esRef.current.close()
        esRef.current = null
      }
    }
  }, [onEvent, addAlert])
}
