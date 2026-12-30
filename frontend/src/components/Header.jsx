import { Link } from 'react-router'
import { useAccount } from '../services/auth'
import ConnectionStatus from './ConnectionStatus'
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
  return (<header>
        <div className="frame top flex items-center justify-between gap-2">
          <div className="brand flex items-center gap-2"><Mark />{text.name}</div>
          <div className="controls flex items-center">
            <ConnectionStatus text={text} />
            <div role="group" aria-label={text.language} className="languages flex">
              {['en', 'ne'].map(code => (
                <button key={code} lang={code} type="button" aria-pressed={language === code}
                  aria-label={code === 'en' ? 'EN (English)' : 'नेपाली'} onClick={() => setLanguage(code)}>
                  {code === 'en' ? 'EN' : 'नेपाली'}
                </button>
              ))}
            </div>
            <Link className="header-link" to={user ? '/account' : '/login'}>
              {user ? t('Account','खाता') : t('Sign in','लग इन')}
            </Link>
          </div>
          <nav className="market-nav" aria-label={t('Discover','गन्तव्य')}>
            <Link to="/">{t('Home','गृहपृष्ठ')}</Link>
            <Link to="/plan">{text.plan}</Link>
            <Link to="/explore">{t('Explore','खोज्नुहोस्')}</Link>
            <Link to="/communities">{t('Communities','समुदायहरू')}</Link>
            {user&&<NotificationBadge/>}
          </nav>
        </div>
      </header>)
}
