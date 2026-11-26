import axios from 'axios'

const BASE = 'http://localhost:8000'

const api = axios.create({ baseURL: BASE })

export const getHealth = () => api.get('/api/health')
export const getDashboardStats = (period = 'all') => api.get(`/api/dashboard/stats?period=${period}`)
export const getTimeline = (period = '1h') => api.get(`/api/dashboard/timeline?period=${period}`)

export const getEvents = (params = {}) => api.get('/api/events', { params })
export const getRecentEvents = (limit = 50) => api.get(`/api/events/recent?limit=${limit}`)
export const getEvent = (id) => api.get(`/api/events/${id}`)
export const clearEvents = () => api.delete('/api/events/clear')
export const exportEvents = (format = 'csv') =>
  api.get(`/api/events/export?format=${format}`, { responseType: 'blob' })

export const getBlockedIPs = () => api.get('/api/blocked-ips')
export const unblockIP = (ip) => api.post(`/api/blocked-ips/${encodeURIComponent(ip)}/unblock`)
export const clearBlockedIPs = () => api.delete('/api/blocked-ips/clear')

export const getIPDetail = (ip) => api.get(`/api/ips/${encodeURIComponent(ip)}`)
export const getIPEvents = (ip) => api.get(`/api/ips/${encodeURIComponent(ip)}/events`)

export const SSE_URL = `${BASE}/api/dashboard/stream`
