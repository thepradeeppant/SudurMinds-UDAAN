import { Link } from 'react-router'
import { useAccount } from '../services/auth'
import { categories } from '../services/marketplace'
import './home.css'

// Line drawings use the same ink and terracotta as the landscape and wordmark.
const drawings = {
  stay: ['M3 15 16 4l13 11M6 13v14h20V13M13 27v-9h6v9M10 6V4H7v5','M13 12h6M16 9v6'],
  meal: ['M3 16h26c-1 7-5.5 11-13 11S4 23 3 16ZM10 29h12M5 20h22','M10 12C4 7 13 7 9 3M17 12c-6-5 3-5-1-9M24 12c-6-5 3-5-1-9'],
  guide: ['M3 28 14 9l6 10 3-5 7 14ZM10 16l4 2 3-3M14 9V2','M14 3h9l-3 2 3 2h-9'],
  workshop: ['M7 27h18M10 27C-2 13 17 14 10 5h12c-7 9 12 8 0 22M10 8h12M7 21h18','M8 17h16M11 21l3-4 4 4 3-4'],
  farm: ['M3 26q13-9 26 0M5 29q11-7 22 0M16 22v-6Q15 4 3 5q0 11 13 11ZM16 18Q16 6 29 4q0 12-13 14Z','M8 10l7 6m2 1 7-7'],
  culture: ['M12 23V8l15-4v16M12 12l15-4','M12 23a5 4 0 1 1-10 0 5 4 0 0 1 10 0Zm15-3a5 4 0 1 1-10 0 5 4 0 0 1 10 0Z'],
  product: ['M5 10h22l2 18H3ZM11 13V8a5 5 0 0 1 10 0v5','m16 16 4 4-4 4-4-4Z'],
}

export default function Home() {
  const { text, t } = useAccount()
  return <main className="home">
    <section className="panorama">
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
          <Link className="primary route-start" to="/plan">
            {text.plan}
            <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
              <path d="M3 12h17m-7-7 7 7-7 7"/>
            </svg>
          </Link>
        </div>
      </div>
    </section>
    <nav className="interests frame" aria-label={t('Explore by category','वर्गअनुसार खोज्नुहोस्')}>
      {Object.entries(drawings).map(([category,[outline,accent]]) =>
        <Link key={category} to={'/explore?category='+category}>
          <svg width="34" height="34" viewBox="0 0 32 32" fill="none" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
            <path d={outline}/><path stroke="#bb5427" d={accent}/>
          </svg>
          {t(...categories[category])}
        </Link>
      )}
      <Link className="all-interests" to="/explore">
        <svg width="32" height="32" viewBox="0 0 32 32" fill="none" stroke="currentColor" strokeWidth="1.7" aria-hidden="true">
          <rect x="4" y="4" width="9" height="9" rx="2"/>
          <rect x="19" y="4" width="9" height="9" rx="2"/>
          <rect x="4" y="19" width="9" height="9" rx="2"/>
          <circle cx="23.5" cy="23.5" r="4.5" stroke="#bb5427"/>
        </svg>
        {t('View all','सबै हेर्नुहोस्')}
      </Link>
    </nav>
  </main>
}
