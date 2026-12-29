const base = import.meta.env.VITE_API_BASE_URL || '/api'

export async function checkHealth(signal) {
  const response = await fetch(base + '/health', {
    signal: AbortSignal.any([signal, AbortSignal.timeout(5000)]),
    cache: 'no-store',
  })
  if (!response.ok) return false
  const result = await response.json()
  return result.status === 'ok' && result.database === 'connected'
}
