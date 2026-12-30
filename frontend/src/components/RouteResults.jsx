import {lazy,Suspense,useEffect,useMemo,useRef,useState} from 'react'
import {useAccount} from '../services/auth'
import {dateTime} from '../services/marketplace'
import {duration,pointId,position} from '../services/journey'
import JourneySummary from './JourneySummary'
import {Link,useNavigate} from 'react-router'
import {preferences,requestPlan} from '../services/planner'
import StopCard from './StopCard'
const RouteMap=lazy(()=>import('./RouteMap'))

export default function RouteResults({data,form,places,max,update}){
  const {t,language,setDraft}=useAccount()
  const [highlight,setHighlight]=useState(null)
  const [map,setMap]=useState(false)
  const {limit,scope}=form
  const {origin,destination}=form
  const endpoints=useMemo(()=>{
    const pair=[origin,destination].map(id=>places.find(p=>p.public_id===id))
    return {pins:pair,points:pair.map(position),names:pair.map(p=>p['name_'+language])}
  },[origin,destination,places,language])
  const {pins,points,names}=endpoints
  const near=data.source==='osm-local'&&data.matches.find(m=>m.community.public_id===pins[0]?.community&&m.available)
  const navigate=useNavigate()
  const [example,build]=useState('')
  const current=useRef(null)
  useEffect(()=>()=>{current.current=null},[])
  async function dayTrip(){
    const token=Symbol()
    current.current=token
    build('working')
    try{
      const pref=preferences({...form,selected:[pointId(near)]})
      pref.interests=['food','workshop','nature']
      const draft=await requestPlan('generate',pref,{transport:100000,tax:0,park:0})
      if(current.current!==token)return
      setDraft(draft)
      navigate('/itinerary/compare')
    }catch{build('failed')}
  }
  function focus(id,fromMap=false){
    setHighlight(id)
    setMap(!fromMap)
    requestAnimationFrame(()=>{
      if(fromMap)document.getElementById('stop-'+id)?.querySelector('h3 button')?.focus()
      else if(window.matchMedia('(max-width: 840px)').matches)document.querySelector('.route-map')?.focus()
    })
  }
  return <>
    {data.source==='osm-local'&&<div className="road-estimate" role="status">
      <strong>{(data.meters/1000).toFixed(1)} km · {pins.map(p=>p['name_'+language]).join(' → ')}</strong>
      <p>{t('Modelled driving time excludes traffic, road closures and walking. Road points can be away from the entrance.','अनुमानमा ट्राफिक, सडक बन्द र पैदल समय समावेश छैन। सडक बिन्दु प्रवेशद्वारभन्दा टाढा हुन सक्छ।')}</p>
      <p>{pins.map(p=>p.offset+' m').join(' / ')} · {t('Straight-line gaps at start and end','सुरु र अन्त्यको सीधा दूरी')}</p>
    </div>}
    {data.mode==='regional'?<p className="my-4 font-semibold">
      {t('Estimated driving time','अनुमानित सवारी समय')} · {duration(data.total,t)}
    </p>:<>
    <JourneySummary {...{data,limit,scope,max,update}}/>
    {near&&!data.selected.length&&<div className="my-4">
     <button className="secondary" disabled={example==='working'} onClick={dayTrip}>{t('Build a sample day in ','नमुना दिनको योजना · ')}{pins[0]['name_'+language]} →</button>
     <p>{t('Fictional day trip for one · NPR 5,000 budget including NPR 1,000 for travel. No park visit or extra tax in this example.','एक जनाको नमुना यात्रा · रु ५,००० को बजेटमा यातायात रु १,०००। यस नमुनामा निकुञ्ज भ्रमण र थप कर छैन।')}</p>
     {example==='failed'&&<p role="alert">{t('Check your route and try again.','मार्ग जाँचेर फेरि प्रयास गर्नुहोस्।')}</p>}
    </div>}
    {data.within&&data.selected.length>0&&<Link className="primary mt-3" to="/itinerary" onClick={()=>setDraft({
      preferences:preferences({...form,selected:data.selected}),
      stops:data.selected.map(id=>data.matches.find(m=>pointId(m)===id).community)
    })}>{t('Create itinerary','यात्रा योजना बनाउनुहोस्')} →</Link>}
    <div className="result-heading">
      <h2 aria-live="polite">{data.matches.length?t('Community stops','समुदायका बिसौनी')+' · '+data.matches.length:t('No matching stops','मिल्ने बिसौनी भेटिएन')}</h2>
      <p>{data.source==='osm-local'?t('Local OSM estimate','स्थानीय OSM अनुमान'):data.mode==='demo'?t('Controlled demo','नमुना समय'):'© openrouteservice · © OpenStreetMap contributors'} · {dateTime(data.estimated_at*1000,language)}</p>
    </div>
    {!!data.removed&&<p role="alert">{t('Removed stops that are no longer eligible','अब उपलब्ध नभएका बिसौनी हटाइयो')} · {data.removed}</p>}
    {!!data.inaccessible&&<p>{t('Excluded without an accessible meeting point','पहुँचयोग्य भेट्ने स्थान नभएकाले छुटेका')} · {data.inaccessible}</p>}
    {!data.matches.length&&<p>{t('Try a different departure, a larger limit or include unavailable stops.','प्रस्थान, समय सीमा वा अनुपलब्ध स्थानको छनोट बदल्नुहोस्।')}</p>}
    <div className="view-switch">
      <button aria-pressed={!map} onClick={()=>setMap(false)}>{t('List','सूची')}</button>
      <button aria-pressed={map} onClick={()=>setMap(true)}>{t('Map','नक्सा')}</button>
    </div>
    </>}
    <div className={data.mode==='regional'?'show-map':'route-results '+(map||!data.matches.length?'show-map':'show-list')}>
      <div className="stop-list">
        {data.matches.map((item,i)=><StopCard number={i+1} key={pointId(item)} {...{item,focus,highlight,update,max,scope}} selected={data.selected}/>)}
      </div>
      <Suspense fallback={<p role="status">{t('Loading map…','नक्सा खुल्दै…')}</p>}>
        <RouteMap data={data} points={points} names={names} highlight={highlight} onPick={id=>focus(id,true)}/>
      </Suspense>
    </div>
  </>
}
