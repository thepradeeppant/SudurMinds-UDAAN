import {Link,useParams} from 'react-router'
import {useAccount,useResource} from '../services/auth'
import {closed,requestPath,useOperation} from '../services/bookings'
import {currentQuote} from '../services/quotations'
import {money} from '../services/planner'
import {Status} from '../components/Forms'
import RequestStatus,{RequestNotice} from '../components/RequestStatus'
import RequestSummary,{Total} from '../components/RequestSummary'
import RequestComments from '../components/RequestComments'
import RequestTimeline from '../components/RequestTimeline'
import QuoteComparison from '../components/QuoteComparison'

export default function RequestDetails(){
  const {id}=useParams()
  const {t}=useAccount()
  const op=useOperation()
  const r=useResource(requestPath(id))
  if(!r||r.failed)return <Status data={r}/>
  function cancel(path,version){
    if(window.confirm(t('Cancel the selected request for free?','छानिएको अनुरोध निःशुल्क रद्द गर्ने?')))op.act(path+'/cancel',{version})
  }
  return <div className="rq">
    <Link className="text-link" to="/requests">← {t('My requests','मेरा अनुरोध')}</Link>
    <h1>{r.reference}</h1>
    <p>{r.reviewed}/{r.parts.length} {t('reviewed','समीक्षा भयो')} · {t('Private budget','निजी बजेट')} {money(r.budget)}</p>
    <Total amount={r.total} guests={r.parts[0].guests} estimate/>
    {r.excluded.map((x,i)=><small key={i}>{t('Excluded','समावेश छैन')} · {x.title} · {money(x.cost)}</small>)}
    {!r.parts.some(p=>p.confirmed_at)&&<RequestNotice/>}
    {!r.closed_at&&!r.parts.some(p=>p.confirmed_at)&&<div className="row"><Link className="secondary" to={requestPath(id)+'/amend'}>{t('Amend request','अनुरोध संशोधन')}</Link>
      <button disabled={op.busy} className="text-link" onClick={()=>cancel(requestPath(id),r.version)}>{t('Cancel entire request','पूरै अनुरोध रद्द गर्नुहोस्')}</button></div>}
    {r.parts.map(p=>{
      const quote=currentQuote(p)||p.quotes.find(q=>q.result==='accepted'&&q.revision===p.revision)
      return <article key={p.id} className="rq-box">
        <div className="row"><h2>{p.community}</h2><RequestStatus part={p}/></div>
        {p.workflow&&<Link className="text-link" to={'/trips/'+p.id}>{t('Open trip','यात्रा हेर्नुहोस्')} →</Link>}
        {!p.workflow&&p.kind==='group'&&<p>{t('Collective request · capacity unverified','सामूहिक अनुरोध · क्षमता जाँच बाँकी')}</p>}
        <RequestSummary part={p}/>
        {p.status==='revision_requested'&&<p className="rq-note">{p.events.findLast(e=>e.note)?.note}</p>}
        {quote&&<QuoteComparison part={p} quote={quote} request={r} op={p.status==='quoted'?op:null}/>}
        {p.status==='expired'&&<button className="primary" disabled={op.busy} onClick={()=>op.act('/request-parts/'+p.id+'/requote',{version:p.version})}>{t('Ask for a fresh quote','नयाँ प्रस्ताव माग्नुहोस्')}</button>}
        {!p.confirmed_at&&!closed(p)&&r.parts.length>1&&<button disabled={op.busy} className="text-link" onClick={()=>cancel('/request-parts/'+p.id,p.version)}>{t('Cancel this community only','यो समुदाय मात्र रद्द गर्नुहोस्')}</button>}
        <RequestComments part={p} op={op}/>
        <RequestTimeline part={p}/>
      </article>
    })}
    {op.error&&<p role="alert">{op.error}</p>}
  </div>
}
