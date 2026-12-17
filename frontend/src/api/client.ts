import axios, { AxiosError } from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api/v1'

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: { 'Content-Type': 'application/json' },
})

apiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem('qb_access_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

let isRefreshing = false
let pendingQueue: Array<(token: string | null) => void> = []

apiClient.interceptors.response.use(
  (response) => response,
  async (error: AxiosError) => {
    const originalRequest: any = error.config
    if (error.response?.status === 401 && !originalRequest?._retry) {
      const refresh = localStorage.getItem('qb_refresh_token')
      if (!refresh) {
        return Promise.reject(error)
      }
      if (isRefreshing) {
        return new Promise((resolve, reject) => {
          pendingQueue.push((newToken) => {
            if (!newToken) return reject(error)
            originalRequest.headers.Authorization = `Bearer ${newToken}`
            resolve(apiClient(originalRequest))
          })
        })
      }
      originalRequest._retry = true
      isRefreshing = true
      try {
        const res = await axios.post(`${API_BASE_URL}/auth/token/refresh/`, { refresh })
        const newAccess = res.data.access
        localStorage.setItem('qb_access_token', newAccess)
        pendingQueue.forEach((cb) => cb(newAccess))
        pendingQueue = []
        originalRequest.headers.Authorization = `Bearer ${newAccess}`
        return apiClient(originalRequest)
      } catch (refreshErr) {
        localStorage.removeItem('qb_access_token')
        localStorage.removeItem('qb_refresh_token')
        pendingQueue.forEach((cb) => cb(null))
        pendingQueue = []
        return Promise.reject(refreshErr)
      } finally {
        isRefreshing = false
      }
    }
    return Promise.reject(error)
  }
)

export function extractErrorMessage(err: unknown, fallback = 'Request failed'): string {
  const anyErr = err as any
  return (
    anyErr?.response?.data?.error?.message ||
    anyErr?.response?.data?.detail ||
    anyErr?.message ||
    fallback
  )
}
