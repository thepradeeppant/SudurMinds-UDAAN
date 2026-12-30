import {lazy,Suspense,useState} from 'react'
import {useAccount} from '../services/auth'
import {dateTime} from '../services/marketplace'
import {pointId,position} from '../services/journey'
import JourneySummary from './JourneySummary'
import {Link} from 'react-router'
import StopCard from './StopCard'
const RouteMap=lazy(()=>import('./RouteMap'))

export default function RouteResults({data,form,places,max,update}){
  const {t,language,setDraft}=useAccount()
  const [highlight,setHighlight]=useState(null)
  const [map,setMap]=useState(false)
  const {limit,scope}=form
  const pins=[form.origin,form.destination].map(id=>places.find(p=>p.public_id===id))
  function focus(id,fromMap=false){
    setHighlight(id)
    setMap(!fromMap)
    requestAnimationFrame(()=>{
      if(fromMap)document.getElementById('stop-'+id)?.querySelector('button')?.focus()
      else if(window.matchMedia('(max-width: 840px)').matches)document.querySelector('.route-map')?.focus()
    })
  }
  return <>
    <JourneySummary {...{data,limit,scope,max,update}}/>
    {data.within&&data.selected.length>0&&<Link className="primary mt-3" to="/itinerary" onClick={()=>setDraft(null)}>{t('Create itinerary','यात्रा योजना बनाउनुहोस्')} →</Link>}
    <div className="result-heading">
      <h2 aria-live="polite">{data.matches.length?t('Community stops','समुदायका बिसौनी')+' · '+data.matches.length:t('No matching stops','मिल्ने बिसौनी भेटिएन')}</h2>
      <p>{data.mode==='demo'?t('Controlled demo','नमुना समय'):'© openrouteservice · © OpenStreetMap contributors'} · {dateTime(data.estimated_at*1000,language)}</p>
    </div>
    {!!data.removed&&<p role="alert">{t('Removed stops that are no longer eligible','अब उपलब्ध नभएका बिसौनी हटाइयो')} · {data.removed}</p>}
    {!!data.inaccessible&&<p>{t('Excluded without an accessible meeting point','पहुँचयोग्य भेट्ने स्थान नभएकाले छुटेका')} · {data.inaccessible}</p>}
    {!data.matches.length&&<p>{t('Try a different departure, a larger limit or include unavailable stops.','प्रस्थान, समय सीमा वा अनुपलब्ध स्थानको छनोट बदल्नुहोस्।')}</p>}
    <div className="view-switch">
      <button aria-pressed={!map} onClick={()=>setMap(false)}>{t('List','सूची')}</button>
      <button aria-pressed={map} onClick={()=>setMap(true)}>{t('Map','नक्सा')}</button>
    </div>
    <div className={'route-results '+(map?'show-map':'show-list')}>
      <div className="stop-list">
        {data.matches.map(item=><StopCard key={pointId(item)} {...{item,focus,highlight,update,max,scope}} selected={data.selected}/>)}
      </div>
      <Suspense fallback={<p role="status">{t('Loading map…','नक्सा खुल्दै…')}</p>}>
        <RouteMap data={data} points={pins.map(position)} names={pins.map(p=>p['name_'+language])} highlight={highlight} onPick={id=>focus(id,true)}/>
      </Suspense>
    </div>
  </>
}
