import { useCallback, useLayoutEffect, useRef, useState } from 'react'
import { Link, NavLink, useLocation, useNavigationType } from 'react-router'
import { useAccount } from '../services/auth'
import NotificationBadge from './NotificationBadge'

function Mark() {
  return <img width="56" height="46" src="/sajha-yatra.svg" alt="" />
}


const icons={
  '/plan':'M4 18h12a4 4 0 1 0 0-8H8a3 3 0 0 1 0-6h10 M15 1l3 3-3 3 M4 15a3 3 0 1 1 0 6 3 3 0 1 1 0-6',
  '/explore':'M20 20l-5-5 M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0',
  '/communities':'M2 12l10-9 10 9M5 10v11h14V10M10 21v-7h4v7',
  '/itinerary':'M5 5h15v16H5z M9 3v4m7-4v4M5 10h15M9 15l2 2 5-4',
  '/requests/new':'M9 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8M2 20c0-8 14-8 14 0M16 4a4 4 0 0 1 0 8m2 3q4 1 4 5',
}

function MobileMenu({close,links,account}){
  const {user,t,text}=useAccount()
  const panel=useRef(null)
  useLayoutEffect(()=>{
    const el=panel.current
    el.showModal?.()
    if(!el.open)el.open=true
    const wide=window.matchMedia?.('(min-width:961px)')
    const onResize=()=>{if(wide.matches)close()}
    wide?.addEventListener('change',onResize)
    window.addEventListener('popstate',close)
    return ()=>{
      wide?.removeEventListener('change',onResize)
      window.removeEventListener('popstate',close)
      el.close?.()
    }
  },[close])
  const entries=[links[0],['/itinerary',t('Itinerary','यात्रा योजना')],...links.slice(1)]
  return <dialog ref={panel} id="mobile-menu" aria-label={t('Menu','मेनु')} className="mobile-panel"
    onCancel={close} onClick={e=>{if(e.target===panel.current||e.target.closest('a'))close()}}>
    <div className="panel-inner">
      <div className="panel-head">
        <Link to="/" className="brand flex items-center gap-2"><Mark/>{text.name}</Link>
        <button type="button" aria-label={t('Close menu','मेनु बन्द गर्नुहोस्')} onClick={close}>
          <svg width="23" height="23" viewBox="0 0 24 24" stroke="currentColor" strokeWidth="2" strokeLinecap="round" aria-hidden="true"><path d="M5 5L19 19M5 19L19 5"/></svg>
        </button>
      </div>
      <nav aria-label={t('Discover','गन्तव्य')}>
        {entries.map(([to,label])=><NavLink key={to} to={to}>
          <svg width="22" height="22" viewBox="0 0 24 24" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round" fill="none" aria-hidden="true"><path d={icons[to]}/></svg>
          {label}<span aria-hidden="true">›</span>
        </NavLink>)}
        {user&&<NotificationBadge/>}
      </nav>
      <Link className="primary" to={account[0]}>{account[1]} <span aria-hidden="true">→</span></Link>
    </div>
  </dialog>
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
  const close = useCallback(() => {
    setOpen(false)
    trigger.current?.focus()
  },[])
  const links=[['/plan',text.plan],['/explore',t('Explore','खोज्नुहोस्')],['/communities',t('Communities','समुदायहरू')],['/requests/new',t('Group trips','समूह यात्रा')]]
  const account=user?['/account',t('Account','खाता')]:['/login',t('Sign in','लग इन')]
  function escape(event) {
    if (open && event.key === 'Escape') {
      close()
    }
  }
  return <header className="site-header" onKeyDown={escape}>
    <div id="connection-alert" />
    <div className="frame top">
      <Link className="brand flex items-center gap-2" to="/">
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
        aria-label={t('Menu','मेनु')} aria-haspopup="dialog" aria-controls={open?'mobile-menu':undefined} onClick={() => setOpen(!open)}>
        <svg width="24" height="24" viewBox="0 0 24 24" stroke="currentColor" strokeWidth="2" strokeLinecap="round" aria-hidden="true">
          <path d={open ? 'M5 5L19 19M5 19L19 5' : 'M3 5H21M3 12H21M3 19H21'}/>
        </svg>
      </button>
      <nav id="main-nav" className="market-nav" aria-label={t('Discover','गन्तव्य')}>
        {links.filter(([to])=>pathname!=='/'||to!=='/plan').map(([to,label])=><NavLink key={to} to={to}>{label}</NavLink>)}
        {user&&!open&&<NotificationBadge/>}
      </nav>
      <Link id="account-link" className="header-link" to={account[0]}>{account[1]}</Link>
      {open&&<MobileMenu {...{close,links,account}}/>}
    </div>
  </header>
}
