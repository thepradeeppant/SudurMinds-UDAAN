import { useEffect, useState } from 'react'
import ConnectionStatus from './components/ConnectionStatus'
import { translations } from './translations'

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

export default function App() {
  const [language, setLanguage] = useState('en')
  const text = translations[language]
  useEffect(() => {
    document.documentElement.lang = language
    document.title = text.name
  }, [language, text])

  return (
    <div className="shell flex min-h-svh flex-col" lang={language}>
      <header>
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
          </div>
        </div>
      </header>
      <main className="relative isolate flex flex-1 items-center">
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
          </div>
        </div>
      </main>
      <footer>
        <div className="frame flex items-center justify-between gap-4">
          <span>{text.pilot}</span>
          <span lang="en" className="event flex items-center gap-3">UDAAN <i /> ST04</span>
        </div>
      </footer>
    </div>
  )
}
