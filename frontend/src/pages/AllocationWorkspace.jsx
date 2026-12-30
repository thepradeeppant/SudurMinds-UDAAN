import {useEffect} from 'react'
import {Link,useParams,useNavigate} from 'react-router'
import {useAccount,useResource} from '../services/auth'
import {inboxPath} from '../services/bookings'
import {path,useAllocation} from '../services/allocations'
import {Status} from '../components/Forms'
import AllocationItems from '../components/AllocationItems'
import AllocationSummary from '../components/AllocationSummary'
import AllocationBreakdown from '../components/AllocationBreakdown'
import ShortageNotice from '../components/ShortageNotice'

export default function AllocationWorkspace(){
  const {id}=useParams()
  const {t,update}=useAccount()
  const navigate=useNavigate()
  const d=useResource(path(id))
  const op=useAllocation({...d,partId:id})
  const expiry=Math.min(...(d?.held||[]).filter(r=>r.state==='held').map(r=>r.expires_at))
  useEffect(()=>{
    if(!Number.isFinite(expiry))return
    const timer=setTimeout(()=>update().catch(()=>{}),Math.max(5000,expiry*1000-Date.now()+1000))
    return ()=>clearTimeout(timer)
  },[expiry,update])
  if(!d||d.failed)return <Status data={d}/>
  const matched=d.items.every(x=>x.specification)
  const pending=d.overrides.length>0
  const full=['held','committed'].includes(d.state)
  return <div className="rq allocation">
    <Link className="text-link" to={inboxPath(id)}>← {t('Request details','अनुरोध विवरण')}</Link>
    <h1>{t('Collective allocation','सामूहिक बाँडफाँट')}</h1>
    {d.demo&&<span className="eyebrow">{t('Fictional demo','काल्पनिक नमुना')}</span>}
    <AllocationSummary data={d}/>
    {!!d.held.length&&<Link className="text-link" to={'/workflows/'+id}>{t('Review provider responses','प्रदायकको जवाफ हेर्नुहोस्')} →</Link>}
    <p>{d.terms.guests} {t('travellers · Nepal time','यात्री · नेपाल समय')} · {d.terms.place}</p>
    {[d.terms.diet,d.terms.access,d.terms.instructions].filter(Boolean).map((v,i)=><p key={i}>{v}</p>)}
    {!d.policy&&<p role="alert">{t('An approved rotation policy is required.','स्वीकृत पालो नीति आवश्यक छ।')}</p>}
    <ShortageNotice data={d}/>
    <AllocationBreakdown data={d}/>
    {d.overrides.map(x=><div className="rq-note" key={x.id}>
      <p>{t('Pending independent review','स्वतन्त्र समीक्षा बाँकी')} · {x.note}</p>
      <p>{d.items.find(i=>i.position===x.change.position)?.title} · {d.plan?.items.find(i=>i.position===x.change.position)?.choices.find(c=>c.listing===x.change.listing)?.name} × {x.change.quantity}</p>
      {x.independent&&[true,false].map(approve=><button key={String(approve)} className="secondary" disabled={op.busy} onClick={()=>op.act('/allocation-overrides/'+x.id+'/review',{approve})}>{approve?t('Approve change','स्वीकार'):t('Reject','अस्वीकार')}</button>)}
    </div>)}
    <AllocationItems data={d} op={op}/>
    {op.error&&<p role="alert">{op.error}</p>}
    <div className="row">
      {!full&&<button className="secondary" disabled={op.busy||!matched||!d.policy} onClick={()=>op.send(d.id?'recalculate':'preview')}>{d.plan||d.held.length?t('Recalculate','फेरि गणना'):t('Generate proposal','प्रस्ताव बनाउनुहोस्')}</button>}
      {!!d.plan?.lines.length&&!d.plan.unresolved&&!pending&&<button className="primary" disabled={op.busy} onClick={()=>op.send('approve',{partial:d.plan.missing})}>{d.plan.missing?t('Hold available portion only','उपलब्ध भाग मात्र रोक्का'):t('Approve and hold','स्वीकृत गरेर रोक्का')}</button>}
    </div>
    {d.id&&<>
      <Link className="text-link" to={path(id)+'/history'}>{t('Allocation history','बाँडफाँट इतिहास')} →</Link>
      <details><summary>{t('Release or request revised terms','फुकुवा वा संशोधन माग')}</summary>
        <form onSubmit={e=>{
          e.preventDefault()
          const action=e.nativeEvent.submitter?.value
          if(action&&window.confirm(t('Release affected reservations?','सम्बन्धित रोक्का फुकुवा गर्ने?')))op.send(action,{note:e.currentTarget.elements.note.value},action==='requote'?()=>navigate(inboxPath(id)):undefined)
        }}>
          <label>{t('Reason','कारण')}<input required maxLength={300} name="note"/></label>
          <div className="row">{!!d.held.length&&<button className="secondary" disabled={op.busy} value="release">{t('Release all','सबै फुकुवा')}</button>}
            <button className="secondary" disabled={op.busy} value="requote">{t('Return to quote','प्रस्ताव सच्याउनुहोस्')}</button></div>
        </form>
      </details>
    </>}
  </div>
}
