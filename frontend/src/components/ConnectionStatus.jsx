import { useCallback, useEffect, useRef, useState } from 'react'
import { createPortal } from 'react-dom'
import { checkHealth } from '../services/api'

export default function ConnectionStatus({ text }) {
  const [state, setState] = useState('checking')
  const [retrying, setRetrying] = useState(false)
  const request = useRef(null)
  const badge = useRef(null)

  const check = useCallback(async (manual = false) => {
    if (request.current) return
    const controller = new AbortController()
    request.current = controller
    if (manual) setRetrying(true)
    const ok = await checkHealth(controller.signal).catch(() => false)
    if (controller.signal.aborted) return
    request.current = null
    if (ok && document.activeElement?.id === 'retry') badge.current.focus()
    setState(ok ? 'online' : 'offline')
    setRetrying(false)
  }, [])

  useEffect(() => {
    const refresh = () => {
      if (!document.hidden) void check()
    }
    refresh()
    const timer = setInterval(refresh, 10000)
    document.addEventListener('visibilitychange', refresh)
    return () => {
      clearInterval(timer)
      document.removeEventListener('visibilitychange', refresh)
      request.current?.abort()
      request.current = null
    }
  }, [check])

  return (
    <div className="connection">
      <span role="status" aria-atomic="true" tabIndex={-1} ref={badge} className={'badge ' + state}>
        <span aria-hidden="true" />
        {retrying ? text.checking : text[state]}
        {state === 'offline' && !retrying && <span className="sr-only">. {text.error}</span>}
      </span>
      {state === 'offline' && createPortal(
        <div className="error-bar">
          <div className="frame flex flex-wrap items-center justify-between gap-x-3 py-2">
            <p>{text.error}</p>
            <button id="retry" type="button" aria-disabled={retrying} onClick={() => check(true)}>
              {text.retry}
            </button>
          </div>
        </div>, document.getElementById('connection-alert')
      )}
    </div>
  )
}
