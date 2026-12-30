import {useState} from 'react'
import {Link,useNavigate} from 'react-router'
import {useAccount,useResource} from '../services/auth'
import {restore} from '../services/journey'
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
  return <>
    {options.sample&&places.length>=2&&<div className="example-trip">
      <div><strong>{t('Two days in Reed Valley','नर्कट उपत्यकामा दुई दिन')}</strong>
        <p>{t('Fictional example · 1 traveller · 8 services · NPR 5,000 budget','काल्पनिक नमुना · १ यात्री · ८ सेवा · रु ५,००० बजेट')}</p></div>
      <button className="secondary" disabled={busy} onClick={()=>create(()=>samplePlan(options.sample,places))}>{t('Open sample itinerary','नमुना यात्रा खोल्नुहोस्')} →</button>
    </div>}
    {error&&<p role="alert">{t('Check your departure, selected stops and travel window, then retry.','प्रस्थान, बिसौनी र समय जाँचेर फेरि प्रयास गर्नुहोस्।')}</p>}
    {p?<><p>{[p.origin,p.destination].map(id=>places.find(a=>a.public_id===id)?.['name_'+language]).join(' → ')} · {p.selected.length} {t(p.selected.length===1?'selected stop':'selected stops','छानिएका बिसौनी')}</p>
      <PreferenceForm initial={p} expenses={draft?.expenses} busy={busy} submit={(values,fees)=>create(()=>requestPlan('generate',values,fees,draft?.plan?entries(draft.plan).filter(x=>x.locked):[]))}/></>:
      <p className="empty">{t('Select at least one stop on a route to build your own itinerary.','आफ्नो यात्रा बनाउन कम्तीमा एउटा बिसौनी छान्नुहोस्।')} <Link className="text-link" to="/plan">{t('Plan a route','मार्ग बनाउनुहोस्')} →</Link></p>}
  </>
}
export default function ItineraryPreferences(){
  const {t}=useAccount()
  const options=useResource('/planner/options')
  const directory=useResource('/discovery/places')
  const routeOptions=useResource('/discovery/options')
  const data=[options,directory,routeOptions]
  return <main className="frame market trip">
    <Link className="text-link" to="/plan">← {t('Route','मार्ग')}</Link>
    <h1>{t('Plan your journey','यात्रा योजना बनाउनुहोस्')}</h1>
    {data.every(x=>x&&!x.failed)?<Start {...{options,directory,routeOptions}}/>:<Status data={data.find(x=>x?.failed)}/>}
  </main>
}
