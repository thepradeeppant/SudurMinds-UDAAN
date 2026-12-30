import { createContext, useContext, useEffect, useState } from 'react'

export const AccountContext = createContext(null)
export const useAccount = () => useContext(AccountContext)

const base = import.meta.env.VITE_API_BASE_URL || '/api'

export async function api(path, method='GET', data, notify=true, signal) {
  const options = { method, cache: 'no-store', credentials: 'same-origin',signal }
  if (method !== 'GET') {
    const challenge = await api('/auth/csrf','GET',undefined,false,signal)
    options.headers = { 'Content-Type': 'application/json', 'X-CSRF-Token': challenge.csrf }
    options.body = JSON.stringify(data ?? {})
  }
  const response = await fetch(base + path, options)
  const seconds = response.headers.get('X-Session-Seconds')
  if(seconds !== null) window.dispatchEvent(new CustomEvent('session-deadline', {detail:Number(seconds)}))
  if (!response.ok) {
    if (notify && response.status === 401 && path !== '/auth/login')
      window.dispatchEvent(new Event('session-ended'))
    throw Object.assign(new Error('Request failed'), {status: response.status})
  }
  return response.json()
}

export function useResource(path) {
  const {revision, user} = useAccount()
  const key = [path, revision, user?.public_id].join('|')
  const [state, set] = useState(null)
  useEffect(() => {
    let active = true
    if (path) api(path).then(data => {
      if (active) set({key, data})
    }).catch(() => { if (active) set({key, data: {failed:true}}) })
    return () => { active = false }
  }, [path, key])
  return state?.key === key ? state.data : null
}
