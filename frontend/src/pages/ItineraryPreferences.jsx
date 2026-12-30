import {useEffect,useState} from 'react'
import {Link,useNavigate} from 'react-router'
import {useAccount,useResource} from '../services/auth'
import {requestJourney} from '../services/discovery'
import {local} from '../services/marketplace'
import {pointId,restore} from '../services/journey'
import {preferences,requestPlan,samplePlan,entries} from '../services/planner'
import PreferenceForm from '../components/PreferenceForm'
import {Status} from '../components/Forms'

function Start({options,directory,routeOptions}){
  const {t,draft,setDraft,language}=useAccount()
  const navigate=useNavigate()
  const [busy,setBusy]=useState(false)
  const [error,setError]=useState(false)
  const places=directory.places
  const [route]=useState(()=>restore(places,routeOptions.mode))
  const p=draft?.preferences||(route?.selected.length?preferences(route):null)
  const [refreshed,setRefreshed]=useState(null)
  // Re-read public names after a refresh. Session storage contains IDs only.
  useEffect(()=>{
    if(draft||!route?.selected.length)return
    const controller=new AbortController()
    requestJourney(route,'recalculate',controller.signal).then(result=>{
      if(!controller.signal.aborted)setRefreshed(route.selected.map(id=>result.matches?.find(m=>pointId(m)===id)?.community))
    }).catch(()=>{if(!controller.signal.aborted)setRefreshed([])})
    return ()=>controller.abort()
  },[draft,route])
  const stops=draft?.stops||refreshed
  const place=id=>places.find(a=>a.public_id===id)?.['name_'+language]
  const community=(id,i)=>stops?.[i]?local(stops[i],language).title:
    draft?.offers?.find(x=>x.stop===id)?.community||t('Community stop','समुदायको बिसौनी')+' '+(i+1)
  async function create(task){
    setBusy(true)
    setError(false)
    try{
      const data=await task()
      setDraft(data)
      navigate(data.plan?'/itinerary/edit':'/itinerary/compare')
    }catch{setError(true)}
    finally{setBusy(false)}
  }
  const sample=options.sample&&places.length>=2&&<div className="example-trip">
      <div><strong>{t('Two-day practice trip','दुई दिने नमुना यात्रा')}</strong>
        <p>{t('Fictional example · 1 traveller · 8 services · NPR 5,000 budget','काल्पनिक नमुना · १ यात्री · ८ सेवा · रु ५,००० बजेट')}</p></div>
      <button className="secondary" disabled={busy} onClick={()=>create(()=>samplePlan(options.sample,places))}>{t('Open sample itinerary','नमुना यात्रा खोल्नुहोस्')} →</button>
    </div>
  return <>
    {error&&<p role="alert">{t('Check your departure, selected stops and travel window, then retry.','प्रस्थान, बिसौनी र समय जाँचेर फेरि प्रयास गर्नुहोस्।')}</p>}
    {p?<div className="plan-grid">
      <aside className="stop-guide">
        <h2>{t('Your route','तपाईंको मार्ग')}</h2>
        <ol>
          <li><small>{t('From','देखि')}</small>{place(p.origin)}</li>
          {p.selected.map((id,i)=><li key={id}><small>{t('Stop','बिसौनी')} {i+1}</small>{community(id,i)}</li>)}
          <li><small>{t('To','सम्म')}</small>{place(p.destination)}</li>
        </ol>
        <Link className="text-link" to="/plan">{t('Change stops','बिसौनी बदल्नुहोस्')} →</Link>
      </aside>
      <PreferenceForm initial={p} expenses={draft?.expenses} demo={routeOptions.mode==='demo'} busy={busy}
        submit={(values,fees)=>create(async()=>({
          ...await requestPlan('generate',values,fees,draft?.plan?entries(draft.plan).filter(x=>x.locked):[]),
          stops
        }))}/>
    </div>:<section className="trip-start">
      <h2>{t('Where would you like to stop?','कहाँ रोकिन चाहनुहुन्छ?')}</h2>
      <p>{t('Choose a route and add up to three communities. We’ll fit activities into your day and show what each one costs.','मार्ग र तीनवटासम्म समुदाय छान्नुहोस्। समयअनुसार गतिविधि र खर्च हेर्नुहोस्।')}</p>
      <Link className="primary" to="/plan">{t('Plan a route','मार्ग बनाउनुहोस्')} →</Link>
    </section>}
    {sample}
  </>
}
export default function ItineraryPreferences(){
  const {t}=useAccount()
  const options=useResource('/planner/options')
  const directory=useResource('/discovery/places')
  const routeOptions=useResource('/discovery/options')
  const data=[options,directory,routeOptions]
  return <main className="frame market trip">
    <h1>{t('Build your itinerary','यात्रा योजना बनाउनुहोस्')}</h1>
    {data.every(x=>x&&!x.failed)?<Start {...{options,directory,routeOptions}}/>:<Status data={data.find(x=>x?.failed)}/>}
  </main>
}
