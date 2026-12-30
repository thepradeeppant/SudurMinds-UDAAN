import {useEffect,useRef,useState} from 'react'
import {Link} from 'react-router'
import {useAccount,useResource} from '../services/auth'
import {local} from '../services/marketplace'
import {defaults,remember,restore,clearJourney} from '../services/journey'
import {requestJourney,reason} from '../services/discovery'
import RouteForm from '../components/RouteForm'
import DistrictExplorer from '../components/DistrictExplorer'
import Corridor from '../components/Corridor'
import LocationConsent from '../components/LocationConsent'
import RouteResults from '../components/RouteResults'
import {Status} from '../components/Forms'

function Browse(){
  const {t,language}=useAccount()
  const data=useResource('/public/communities')
  return <section className="empty">
    <h2>{t('Browse only','समुदाय हेर्नुहोस्')}</h2>
    <p>{t('These communities have no confirmed detour for this journey.','यो यात्राका लागि यी समुदायको थप समय पुष्टि भएको छैन।')}</p>
    <Status data={data}/>
    <ul>{data?.communities?.map(c=><li key={c.public_id}><Link className="text-link" to={'/communities/'+c.public_id}>{local(c,language).title}</Link></li>)}</ul>
    <Link className="text-link" to="/explore">{t('Explore all experiences','सबै अनुभव हेर्नुहोस्')} →</Link>
  </section>
}

function DirectoryPlanner({places,options}){
  const {t}=useAccount()
  const region=places.filter(p=>p.source_ref)
  const examples=places.filter(p=>!p.source_ref)
  const [practice,setPractice]=useState(()=>{const previous=restore(places,options.mode);return !!previous&&examples.some(p=>p.public_id===previous.origin)})
  if(!region.length)return <Planner places={places} options={options}/>
  return <>
    {!!examples.length&&<div className="route-mode">
     <button className="secondary" aria-pressed={!practice} onClick={()=>setPractice(false)}>{t('Regional roads','क्षेत्रीय सडक')}</button>
     <button className="secondary" aria-pressed={practice} onClick={()=>setPractice(true)}>{t('Controlled example','अभ्यास उदाहरण')}</button>
    </div>}
    <Planner key={String(practice)} places={practice?examples:region} options={options}/>
  </>
}

function Planner({places,options}){
  const {t}=useAccount()
  const {mode,max_stops:max}=options
  const disabled=mode==='browse'||places.length<2
  const [saved]=useState(()=>disabled?null:restore(places,mode))
  const regional=!!places[0]?.source_ref
  const initial=()=>regional?{...defaults(places,mode),origin:places[0].public_id,destination:places[1]?.public_id||''}:defaults(places,mode)
  const [form,setForm]=useState(()=>saved||initial())
  const [result,setResult]=useState(null)
  const [request,setRequest]=useState(()=>saved?{params:saved,action:'recalculate'}:null)
  const [retry,setRetry]=useState(null)
  const active=useRef(null)
  const response=useRef(null)
  const reveal=useRef(false)
  useEffect(()=>{
    if(result && reveal.current){
      reveal.current=false
      response.current?.focus({preventScroll:true})
      response.current?.scrollIntoView({block:'start'})
    }
  },[result])
  useEffect(()=>{
    if(!request)return
    const controller=new AbortController()
    active.current=controller
    const {params,action}=request
    function fail(code){
      setResult({reason:code})
      setRetry(request)
    }
    requestJourney(params,action,controller.signal).then(data=>{
      if(controller.signal.aborted)return
      if(data.mode==='browse'){fail(data.reason);return}
      const next={...params,selected:data.selected}
      setForm(next)
      setResult(data)
      if(data.within)remember(next,mode)
      else clearJourney()
    }).catch(err=>{
      if(!controller.signal.aborted)fail(({400:'invalid',429:'quota'})[err.status]||'outage')
    }).finally(()=>{if(!controller.signal.aborted)setRequest(null)})
    return ()=>controller.abort()
  },[request,mode])
  function change(patch){
    active.current?.abort()
    reveal.current=false
    setRequest(null)
    setRetry(null)
    setResult(null)
    clearJourney()
    setForm(f=>({...f,...patch}))
  }
  function run(params,action){
    active.current?.abort()
    reveal.current=action==='search'
    setRetry(null)
    setResult(null)
    setRequest({params,action})
  }
  return <>
    {regional&&<p className="demo-note">{mode==='demo'?t('Fictional services · Road estimates only. Not for navigation.','काल्पनिक सेवा · सडक समय अनुमान मात्र हो। नेभिगेसनका लागि होइन।'):t('Road preview only. No verified community stops.','सडक पूर्वावलोकन मात्र। प्रमाणित बिसौनी छैनन्।')}</p>}
    {!regional&&mode==='demo'&&<p className="demo-note">{t('Fictional demo · Locations and driving times are illustrative. Do not use for navigation.','काल्पनिक नमुना · स्थान र यात्रा समय उदाहरण हुन्। वास्तविक यात्रामा प्रयोग नगर्नुहोस्।')}</p>}
    {disabled?<Corridor/>:<>
      <LocationConsent places={places} disabled={!!request} onSuggest={origin=>change({origin})}/>
      <RouteForm {...{form,places,change,disabled}} preview={mode==='regional'} submit={()=>run(form,'search')} reset={()=>change(initial())} busy={!!request}/>
    </>}
    {disabled&&<p role="status">{reason('disabled',t)}</p>}
    {regional&&<DistrictExplorer {...{places,change,form,run}}/>}
    {mode==='regional'&&<details className="route-example"><summary>{t('View the public road check','सार्वजनिक सडक जाँच हेर्नुहोस्')}</summary><Corridor/></details>}
    {mode==='demo'&&<div className="flex flex-wrap items-center gap-4">
      <Link className="secondary" to="/itinerary">{t('Try the itinerary demo','यात्रा नमुना हेर्नुहोस्')} →</Link>
      <details className="route-example"><summary>{t('View the public road check','सार्वजनिक सडक जाँच हेर्नुहोस्')}</summary><Corridor/></details>
    </div>}
    <section className="route-response" aria-label={t('Route results','मार्गका नतिजा')} ref={response} tabIndex={-1}>
      {request&&<p role="status">{t('Checking routes and availability…','मार्ग र उपलब्धता जाँच्दै…')}</p>}
      {retry&&<div role="alert">{reason(result.reason,t)} <button className="text-link" onClick={()=>run(retry.params,retry.action)}>{t('Retry','पुनः प्रयास')}</button></div>}
      {(disabled||retry)&&<Browse/>}
      {result?.matches&&<RouteResults data={result} form={form} places={places} max={max}
        update={(selected,action='recalculate')=>run({...form,selected},action)}/>}
    </section>
  </>
}

function Directory({reload}){
  const {t}=useAccount()
  const options=useResource('/discovery/options')
  const data=useResource('/discovery/places')
  if(options?.failed||data?.failed)return <><p role="alert">{t('Unable to load places.','स्थान प्राप्त गर्न सकिएन।')}</p>
    <button className="secondary" onClick={reload}>{t('Retry','पुनः प्रयास')}</button><Browse/></>
  if(!options||!data)return <Status/>
  return <DirectoryPlanner places={data.places} options={options}/>
}

export default function PlanRoute(){
  const {t}=useAccount()
  const [attempt,reload]=useState(0)
  return <main className="frame market journey">
    <p className="eyebrow">{t('Sudurpashchim · Nepal','सुदूरपश्चिम · नेपाल')}</p>
    <h1>{t('Plan a route','यात्रा मार्ग बनाउनुहोस्')}</h1>
    <Directory key={attempt} reload={()=>reload(attempt+1)}/>
  </main>
}
