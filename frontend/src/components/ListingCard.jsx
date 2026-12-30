import {Link} from 'react-router'
import {useId,useState} from 'react'
import {useAccount} from '../services/auth'
import {categories,local,money,details,access,answer} from '../services/marketplace'

export function Picture({item}){
  const {language,t}=useAccount()
  const creditId=useId()
  const [failed,setFailed]=useState(false)
  if(item.image&&!failed)return <img className="picture" loading="lazy" decoding="async" src={(import.meta.env.VITE_API_BASE_URL||'/api')+'/public/media/'+item.image} alt={item.image_alt} onError={()=>setFailed(true)} />
  const photo=item.illustration
  if(photo&&!failed){
    const src=['ghodaghodi','dodhara'].includes(photo.key)?'/'+photo.key+'.jpg':
      (import.meta.env.VITE_API_BASE_URL||'/api')+'/demo/photos/'+photo.key
    return <figure className="example-photo">
      <img className="picture" loading="lazy" decoding="async" src={src} alt={t('Illustration','नमुना तस्बिर')+' · '+photo[language]} onError={()=>setFailed(true)}/>
      {photo.source&&<>
      <button type="button" className="photo-info" aria-label={t('Photo source','तस्बिरको स्रोत')+' · '+photo[language]} popoverTarget={creditId}>
        <svg width="18" height="18" fill="none" stroke="currentColor" strokeWidth="1.8" viewBox="0 0 24 24" aria-hidden="true">
          <circle cx="12" cy="12" r="9"/><path d="M12 11v6M12 7v2"/>
        </svg>
      </button>
      <figcaption id={creditId} popover="auto">
        <button className="credit-close" type="button" popoverTarget={creditId} popoverTargetAction="hide" aria-label={t('Close','बन्द गर्नुहोस्')}>×</button>
        {t('Illustration','नमुना तस्बिर')} · {photo[language]} · <a href={photo.source} target="_blank" rel="noreferrer">{photo.author}</a>
        {' · '}{photo.version==='CC0'?<a href="https://creativecommons.org/publicdomain/zero/1.0/" target="_blank" rel="noreferrer">CC0</a>:
          <a href={'https://creativecommons.org/licenses/by-sa/'+photo.version+'/'} target="_blank" rel="noreferrer">CC BY-SA {photo.version}</a>}
      </figcaption>
      </>}
    </figure>
  }
  return <div className={'picture drawing '+(item.category||'village')} aria-hidden="true">
    <svg viewBox="0 0 360 180" preserveAspectRatio="xMidYMid slice">
      <circle cx="254" cy="59" r="32" fill="#ffefbf"/>
      <path d="M0 125 93 28l49 47 36-26 77 60 56-40 49 30v81H0" fill="currentColor" opacity=".35"/>
      <path d="m65 57 28-29 32 31-26-12-9 8-7-5z" fill="#fff6dc"/>
      <path d="M0 84q88 5 168 47 84-54 192-43v92H0" fill="currentColor" opacity=".67"/>
      <path d="M0 143q74-48 203 2 74-41 157-25v60H0" fill="currentColor"/>
      <g fill="#ffe6b0"><path d="M203 180q-48-16-7-30t-25-20q31 4 7 13t-5 37"/>
      <path d="M97 117V94h36v23zm42 6v-19h26v19z"/></g>
      <path d="m89 96 26-19 26 19zm45 10 18-14 19 14z" fill="#954725"/>
      <path d="M110 118v-16h9v16m29 7v-13h7v13" fill="currentColor"/>
      <path d="M7 154q42-22 120 1M4 169q61-25 144 0m77-6q80-35 145-22m-125 34q66-25 115-18" stroke="#ffe7bd" opacity=".55" strokeWidth="2" fill="none"/>
    </svg></div>
}
export function Description({item}){
  const {t,language}=useAccount()
  const copy=local(item,language)
  return <>
    <p lang={copy.lang}>{copy.description}</p>
    <dl className="info" lang={language}>
      {Object.entries(details).map(([k,label])=>item[k]&&<div key={k}><dt>{t(...label)}</dt><dd lang={item.language}>{item[k]}</dd></div>)}
      {Object.entries(access).map(([k,label])=>item[k]&&<div key={k}><dt>{t(...label)}</dt><dd>{t(...answer[item[k]])}</dd></div>)}
    </dl>
  </>
}
export default function ListingCard({item}){
  const {t,language}=useAccount()
  const copy=local(item,language)
  const place=local(item.community,language)
  const host=local(item.provider,language)
  return <article className="offer">
    <Picture item={item}/>
    <div className="offer-body">
      <p className="eyebrow">{t(...categories[item.category])}</p>
      <h2><Link to={'/listing/'+item.public_id} lang={copy.lang}>{copy.title}</Link></h2>
      <p><span lang={host.lang}>{host.title}</span> · <span lang={place.lang}>{place.title}</span></p>
      <div className="offer-foot"><strong>{money(item,t)}</strong>
        <span className={item.available?'ready':'closed'}>{item.available?t('Available','उपलब्ध'):item.category==='product'&&item.quantity===0?t('Out of stock','मौज्दात छैन'):t('Unavailable','अनुपलब्ध')}</span>
      </div>
    </div>
  </article>
}
