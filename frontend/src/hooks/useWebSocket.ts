import { useEffect, useRef, useState } from 'react'

export function useWebSocket<T = unknown>(path: string | null, onMessage?: (data: T) => void) {
  const [connected, setConnected] = useState(false)
  const wsRef = useRef<WebSocket | null>(null)
  const onMessageRef = useRef(onMessage)
  onMessageRef.current = onMessage

  useEffect(() => {
    if (!path) return
    const token = localStorage.getItem('qb_access_token')
    if (!token) return

    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
    const wsBase = import.meta.env.VITE_WS_BASE_URL || `${protocol}//${window.location.host}/ws`
    const url = `${wsBase}${path}?token=${encodeURIComponent(token)}`
    const ws = new WebSocket(url)
    wsRef.current = ws

    ws.onopen = () => setConnected(true)
    ws.onclose = () => setConnected(false)
    ws.onmessage = (event) => {
      try {
        const parsed = JSON.parse(event.data) as T
        onMessageRef.current?.(parsed)
      } catch {
        // Ignore malformed frames
      }
    }

    return () => {
      ws.close()
    }
  }, [path])

  return { connected }
}
