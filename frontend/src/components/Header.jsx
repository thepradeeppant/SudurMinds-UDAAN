import { useLayoutEffect, useRef, useState } from 'react'
import { Link, NavLink, useLocation, useNavigationType } from 'react-router'
import { useAccount } from '../services/auth'
import NotificationBadge from './NotificationBadge'

function Mark() {
  return (
    <svg aria-hidden="true" width="56" height="46" viewBox="0 0 56 46" fill="currentColor">
      <circle cx="38" cy="11" r="8" fill="#d36635" />
      <path d="M0 33 20 4l10 15 5-6 21 21-21-12-5 2-10-11-5 9 5-3 8 8Q16 25 0 33Z" />
      <path d="M1 36q22-12 42-5-26-2-13 4 12 5 0 10 4-6-8-8t-1-6Z" />
      <path d="M34 33q12-2 22 4l-11-1Z" fill="#d36635" />
    </svg>
  )
}


export default function Header() {
  const {text, t, language, setLanguage, user} = useAccount()
  const {pathname} = useLocation()
  const navigation = useNavigationType()
  const previousPath = useRef(pathname)
  useLayoutEffect(() => {
    if (navigation !== 'POP' && previousPath.current !== pathname) window.scrollTo(0, 0)
    previousPath.current = pathname
  }, [pathname, navigation])
  const [open,setOpen] = useState(false)
  const trigger = useRef(null)
  const close = () => setOpen(false)
  function escape(event) {
    if (open && event.key === 'Escape') {
      close()
      trigger.current.focus()
    }
  }
  return <header className="site-header" onKeyDown={escape}>
    <div id="connection-alert" />
    <div className="frame top">
      <Link className="brand flex items-center gap-2" to="/" onClick={close}>
        <Mark />{text.name}
      </Link>
      <div role="group" aria-label={text.language} className="languages">
        {['en', 'ne'].map(code => (
          <button key={code} lang={code} type="button" aria-pressed={language === code}
            aria-label={code === 'en' ? 'EN (English)' : 'नेपाली'} onClick={() => setLanguage(code)}>
            {code === 'en' ? 'EN' : 'नेपाली'}
          </button>
        ))}
      </div>
      <button className="menu-trigger" type="button" ref={trigger} aria-expanded={open}
        aria-label={t('Menu','मेनु')} aria-controls="main-nav account-link" onClick={() => setOpen(!open)}>
        <svg width="24" height="24" viewBox="0 0 24 24" stroke="currentColor" strokeWidth="2" strokeLinecap="round" aria-hidden="true">
          <path d={open ? 'M5 5L19 19M5 19L19 5' : 'M3 5H21M3 12H21M3 19H21'}/>
        </svg>
      </button>
      <nav id="main-nav" className="market-nav" aria-label={t('Discover','गन्तव्य')}
        onClick={event => {if (event.target.closest('a')) close()}}>
        <NavLink to="/plan" className={pathname === '/' ? 'menu-only' : undefined}>{text.plan}</NavLink>
        <NavLink to="/explore">{t('Explore','खोज्नुहोस्')}</NavLink>
        <NavLink to="/communities">{t('Communities','समुदायहरू')}</NavLink>
        <NavLink to="/requests/new">{t('Group trips','समूह यात्रा')}</NavLink>
        {user && <NotificationBadge/>}
      </nav>
      <Link id="account-link" className="header-link" to={user ? '/account' : '/login'} onClick={close}>
        {user ? t('Account','खाता') : t('Sign in','लग इन')}
      </Link>
    </div>
  </header>
}
