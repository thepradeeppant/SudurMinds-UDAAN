import { Link } from 'react-router'
import { useAccount } from '../services/auth'

export default function Home() {
  const { text, t, user } = useAccount()
  return (<main className="relative isolate flex flex-1 items-center">
        <div className="panorama" aria-hidden="true" />
        <div className="frame">
          <div className="copy">
            <p className="location flex items-center gap-2">
              <svg width="17" height="20" viewBox="0 0 18 22" fill="none" stroke="currentColor" strokeWidth="1.9" aria-hidden="true">
                <path d="M16 9c0 5-7 11-7 11S2 14 2 9a7 7 0 1 1 14 0Z" />
                <circle cx="9" cy="9" r="2.4" />
              </svg>
              {text.place}
            </p>
            <h1>{text.heading[0]}<br /><em>{text.heading[1]}</em><br />
              <span className="relative inline-block">{text.heading[2]}
                <svg viewBox="0 0 256 14" className="stroke" aria-hidden="true">
                  <path fill="#d27240" d="M1 10Q108 -6 254 7L220 6 250 10Q130 3 6 14L32 9Z" />
                </svg>
              </span>
            </h1>
            <p className="intro">{text.intro}</p>
            <div className="hero-links flex items-center gap-6">
              <Link className="primary" to="/plan">{t('Plan a route','मार्ग योजना')} →</Link>
              <Link className="secondary" to="/explore">{t('Explore','खोज्नुहोस्')}</Link>
              <Link className="text-link" to="/requests/new">{t('Group request','समूह अनुरोध')}</Link>
              <Link className="primary" to={user?'/account':'/register'}>
                {user?t('My account','मेरो खाता'):t('Create account','खाता बनाउनुहोस्')} <span aria-hidden="true">→</span>
              </Link>
              {!user && <Link className="text-link" to="/login">{t('Sign in','लग इन')}</Link>}
            </div>
          </div>
        </div>
      </main>)
}
