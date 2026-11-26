import React, { createContext, useContext, useState, useCallback } from 'react'

const AlertContext = createContext(null)

export function AlertProvider({ children }) {
  const [alerts, setAlerts] = useState([])

  const addAlert = useCallback((event) => {
    const id = Date.now() + Math.random()
    setAlerts(prev => [...prev, { ...event, _alertId: id }].slice(-5))
    setTimeout(() => {
      setAlerts(prev => prev.filter(a => a._alertId !== id))
    }, 8000)
  }, [])

  const removeAlert = useCallback((id) => {
    setAlerts(prev => prev.filter(a => a._alertId !== id))
  }, [])

  return (
    <AlertContext.Provider value={{ alerts, addAlert, removeAlert }}>
      {children}
    </AlertContext.Provider>
  )
}

export const useAlerts = () => useContext(AlertContext)
