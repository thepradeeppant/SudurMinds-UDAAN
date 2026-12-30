import {lazy,Suspense,useState,useEffect} from 'react'
import {Link,Navigate,useNavigate,useParams} from 'react-router'
import {useAccount,useResource} from '../services/auth'
import {entries,requestPlan,money} from '../services/planner'
import {revalidate,savePlan,path} from '../services/itineraries'
import BudgetSummary from '../components/BudgetSummary'
import DayTimeline from '../components/DayTimeline'
import PlanConflicts from '../components/PlanConflicts'
import {Status} from '../components/Forms'
import DownloadItinerary from '../components/DownloadItinerary'

const DayMap=lazy(()=>import('../components/DayMap'))

function Editor({initial}){
  const {t,user,setDraft}=useAccount()
  const navigate=useNavigate()
  const [data,setData]=useState(initial)
  const [day,show]=useState(1)
  const [name,setName]=useState(initial.name||t('My journey','मेरो यात्रा'))
  const [busy,wait]=useState(false)
  const [error,setError]=useState('')
  const [options,compare]=useState(null)
  const {public_id:id,plan,preferences:p}=data
  async function run(action){
    if(busy)return
    wait(true)
    setError('')
    try{await action()}catch(err){
      setError(err.status===409?t('Check for updated prices, a newer saved version or the 10-plan limit. Reopen the plan before retrying.','मूल्य, पछिल्लो संस्करण वा १० योजनाको सीमा जाँच्नुहोस्। योजना फेरि खोल्नुहोस्।'):t('Unable to update. Check your selections and try again.','परिवर्तन भएन। छनोट जाँचेर फेरि प्रयास गर्नुहोस्।'))
    }finally{wait(false)}
  }
  function replace(value){
    setData(value)
    if(!id)setDraft(value)
    compare(null)
  }
  function update(rows){
    run(async()=>replace({...data,...await requestPlan('recalculate',p,data.expenses,rows)}))
  }
  function regenerate(){
    run(async()=>{
      const next=await requestPlan('regenerate',p,data.expenses,entries(plan))
      compare(next)
    })
  }
  function save(){
    run(async()=>{
      const stored=await savePlan(data,name)
      navigate(path(stored.public_id),{replace:true})
      if(id)replace(await revalidate(id))
    })
  }
  const expired=plan.issues.includes('past')
  const lockedMissing=data.missing_count>0
  return <main className="frame market trip">
    <Link className="text-link" to={id?'/itineraries':'/itinerary'}>← {id?t('My itineraries','मेरा योजना'):t('Change preferences','प्राथमिकता बदल्नुहोस्')}</Link>
    <div className="trip-heading">
      <h1>{id?data.name:t('Your itinerary','तपाईंको यात्रा')}</h1>
      <DownloadItinerary data={data} disabled={busy}/>
    </div>
    {data.demo&&<p className="demo-note">{t('Practice itinerary · Driving times are illustrative estimates.','अभ्यास यात्रा · यात्रा समय अनुमानित हो।')}</p>}
    <p>{p.departure.replace('T',' · ')} · {t('Nepal time','नेपाल समय')} · {p.days} {t(p.days===1?'day':'days','दिन')} · {p.travellers} {t(p.travellers===1?'traveller':'travellers','यात्री')}</p>
    {!id&&data.plans?.length>0&&<Link className="text-link" to="/itinerary/compare">{t('Compare alternatives','विकल्प तुलना')}</Link>}
    {data.changed&&<section className="issues" role="alert">
      <strong>{t('Changes detected','परिवर्तन भेटियो')}</strong>
      <p>{t('Saved estimate','पुरानो अनुमान')} {money(data.previous.total)} → {money(plan.summary.total)}</p>
      {data.previous.lines.map((old,i)=>{
        const line=plan.items.find(x=>x.id===old.id)
        return line&&line.price!==old.price?<p key={i}>{line.title} · {money(old.price)} → {money(line.price)}</p>:null
      })}
      {lockedMissing&&<p>{t('An unavailable item has been hidden. Review the remaining items before accepting its removal.','अनुपलब्ध सेवा लुकाइएको छ। हटाउनु अघि बाँकी सेवा जाँच्नुहोस्।')}</p>}
    </section>}
    <PlanConflicts issues={plan.issues}/>
    <div role="status">{busy?t('Checking your plan…','योजना जाँच्दै…'):!plan.issues.length&&!data.changed?t('Ready to review','समीक्षाका लागि तयार'):''}</div>
    {error&&<p role="alert">{error}</p>}
    <div className="trip-layout">
      <div className="trip-days">
        {p.days>1&&<div className="day-switch">
          {Array.from({length:p.days},(_,i)=><button key={i} aria-pressed={day===i+1} onClick={()=>show(i+1)}>{t('Day','दिन')} {i+1}</button>)}
        </div>}
        <Suspense fallback={<p>{t('Loading map…','नक्सा खुल्दै छ…')}</p>}>
          <DayMap key={day} data={data} day={day}/>
        </Suspense>
        <fieldset disabled={busy||expired}>
        <DayTimeline key={day} {...{data,day,update}}/>
        <button className="secondary" onClick={regenerate}>{t('Regenerate unlocked items','खुला सेवा फेरि मिलाउनुहोस्')}</button>
        {options&&<section className="empty">
          <h2>{t('Choose a replacement plan','अर्को योजना छान्नुहोस्')}</h2>
          <PlanConflicts issues={options.reasons}/>
          {options.plans.map(x=><button className="text-link" key={x.modes[0]} onClick={()=>replace({...data,...options,plan:x})}>{money(x.summary.total)} · {x.items.map(y=>y.title).join(', ')}</button>)}
          <button className="secondary" onClick={()=>compare(null)}>{t('Keep current plan','हालको योजना राख्नुहोस्')}</button>
        </section>}
      </fieldset>
      </div>
      <div>
        <BudgetSummary data={data}/>
        {id&&!expired&&!data.changed&&!plan.issues.length&&<Link className="secondary mt-3" to={'/bookings/review/'+id}>{t('Review saved trip for booking','बुकिङका लागि सुरक्षित यात्रा जाँच्नुहोस्')}</Link>}
        {user&&!expired?<form className="save-box" onSubmit={e=>{e.preventDefault();save()}}>
          <label>{t('Trip name','यात्राको नाम')}<input value={name} maxLength={80} required onChange={e=>setName(e.target.value)}/></label>
          <button className="primary" disabled={busy}>{data.changed?t('Acknowledge changes and save','स्वीकार गरी राख्नुहोस्'):plan.issues.length?t('Save incomplete draft','अपूर्ण मस्यौदा राख्नुहोस्'):t('Save itinerary','योजना राख्नुहोस्')}</button>
        </form>:!expired&&<Link className="primary mt-3" to="/login" state={{from:'/itinerary/edit'}}>{t('Sign in to save','राख्न लग इन गर्नुहोस्')} →</Link>}
        {id&&<button disabled={busy} className="text-link" onClick={()=>run(async()=>replace(await revalidate(id)))}>{t('Reload and revalidate saved plan','सुरक्षित योजना फेरि जाँच्नुहोस्')}</button>}
      </div>
    </div>
  </main>
}

export default function ItineraryEditor(){
  const {id}=useParams()
  const {draft,setDraft}=useAccount()
  useEffect(()=>{if(id)setDraft(null)},[id,setDraft])
  const saved=useResource(id?path(id):null)
  if(id&&(!saved||saved.failed))return <main className="frame market"><Status data={saved}/></main>
  if(!id&&!draft?.plan)return <Navigate to="/itinerary" replace/>
  return <Editor key={id||'draft'} initial={id?saved:draft}/>
}
