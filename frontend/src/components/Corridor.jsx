import {useState} from 'react'
import {useAccount} from '../services/auth'
import {duration} from '../services/journey'
import routes from '../services/corridor.json'

const {direct,via}=routes
const project=([lat,lon])=>[42+(lon-80.14)*1060,375-(lat-28.70)*1200]
const line=r=>r.road.map(p=>project(p).join(',')).join(' ')
const points=[direct.road[0],via.road[23],direct.road.at(-1)]
export default function Corridor(){
  const {t}=useAccount()
  const [stop,toggle]=useState(true)
  const route=stop?via:direct
  const label=t('Dhangadhi to Shuklaphanta','धनगढीबाट शुक्लाफाँटा')
  return <section className="corridor">
    <div className="road-chart">
      <svg viewBox="0 0 560 430" role="img" aria-label={label}>
        <path d="M0 0H560V208Q512 112 384 103T94 25L0 134Z" fill="#c3dbbc"/>
        <path d="M0 170Q134 102 248 266T560 378V430H0Z" fill="#c3d8b0"/>
        <polyline points={line(direct)} fill="none" stroke="#fffef4" strokeWidth="12" strokeLinejoin="round"/>
        <polyline points={line(direct)} fill="none" stroke="#1a5146" strokeWidth="5" strokeLinejoin="round"/>
        {stop&&<polyline points={line(via)} fill="none" stroke="#b3481a" strokeWidth="5" strokeDasharray="11 6"/>}
        {points.map((p,i)=>{
          const [x,y]=project(p)
          return i===1&&!stop?null:<g key={i} transform={'translate('+x+','+y+')'}>
            <circle r="14" fill={i===1?'#a2401b':'#153f36'} stroke="#fff" strokeWidth="3"/>
            <text textAnchor="middle" y="5" fill="white" fontWeight="bold">{['A','1','B'][i]}</text>
            <text textAnchor={i===0?'end':'start'} x={i===0?12:-20} y={i===2?41:i===1?-26:38} fill="#153f36" fontSize="18" fontWeight="bold">{[t('Dhangadhi','धनगढी'),t('Mahendranagar Park','महेन्द्रनगर पार्क'),t('Reserve office','आरक्ष कार्यालय')][i]}</text>
          </g>
        })}
      </svg>
    </div>
    <div className="road-copy">
      <span className="eyebrow">{t('Road check · Public landmarks','सडक जाँच · सार्वजनिक स्थान')}</span>
      <h2>{label}</h2>
      <p>{t('From Dhangadhi Bus Park to the road near the mapped reserve office.','धनगढी बसपार्कबाट नक्सामा रहेको आरक्ष कार्यालय नजिकको सडकसम्म।')}</p>
      <label><input type="checkbox" checked={stop} onChange={e=>toggle(e.target.checked)}/> {t('Via Mahendranagar Park','महेन्द्रनगर पार्क हुँदै')}</label>
      <strong>{(route.metres/1000).toFixed(2)} km · {duration(Math.round(route.seconds),t)}</strong>
      <p>{stop?'+'+duration(Math.round(via.seconds-direct.seconds),t)+' '+t('of driving','थप यात्रा'):t('Direct drive','सीधा यात्रा')}</p>
      <p>{t('The road ends 147 m from the mapped office. Entrance, community access and current conditions are unverified.','सडक बिन्दु कार्यालयबाट १४७ मिटर टाढा छ। प्रवेश, समुदाय र सडक अवस्था पुष्टि भएका छैनन्।')}</p>
      <small>{t('Saved driving estimate','सुरक्षित सवारी अनुमान')} · {new Date(route.date).toISOString().slice(0,10)} · <a href="https://routing.openstreetmap.de/about.html">OSRM / FOSSGIS</a> · <a href="https://www.openstreetmap.org/copyright">© OpenStreetMap contributors</a> · <a href="https://www.openstreetmap.org/fixthemap">{t('Fix the map','नक्सा सुधार')}</a></small>
    </div>
  </section>
}
