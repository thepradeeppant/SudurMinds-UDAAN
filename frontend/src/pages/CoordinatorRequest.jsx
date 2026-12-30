import {Link,useParams} from 'react-router'
import {useAccount,useResource} from '../services/auth'
import {closed,inboxPath,useOperation} from '../services/bookings'
import {currentQuote} from '../services/quotations'
import {dateTime} from '../services/marketplace'
import {Status} from '../components/Forms'
import RequestStatus,{RequestNotice} from '../components/RequestStatus'
import RequestSummary,{Total} from '../components/RequestSummary'
import RequestTimeline from '../components/RequestTimeline'
import RequestComments from '../components/RequestComments'
import QuoteComparison from '../components/QuoteComparison'

export default function CoordinatorRequest(){
  const {id}=useParams()
  const {t,language}=useAccount()
  const path=inboxPath(id)
  const p=useResource(path)
  const op=useOperation()
  if(!p||p.failed)return <Status data={p}/>
  const q=currentQuote(p)
  const review=progress=>op.act(path+'/review',{version:p.version,progress})
  const active=!closed(p)&&p.status!=='awaiting_allocation'
  return <div className="rq">
    <Link to="/coordinator/requests" className="text-link">← {t('Coordinator inbox','संयोजकको इनबक्स')}</Link>
    <div className="row"><h1>{p.reference}</h1><RequestStatus part={p}/></div>
    <h2>{p.community}</h2>
    {p.workflow&&<Link className="primary" to={'/workflows/'+id}>{t('Open workflow','कार्य हेर्नुहोस्')} →</Link>}
    {p.status==='awaiting_allocation'&&!p.confirmed_at&&<Link className="primary" to={path+'/allocation'}>{t('Collective allocation','सामूहिक बाँडफाँट')} →</Link>}
    {active&&<p>{p.overdue&&t('Overdue · ','ढिलो · ')}{p.first_response?t('Resolution target','निर्णय लक्ष्य'):t('Reply by','जवाफ दिने समय')} · {dateTime((p.first_response?p.resolution_due:p.response_due)*1000,language)}</p>}
    {active&&p.kind==='group'&&<p>{t('Collective request · verify capacity later. A quote is required.','सामूहिक अनुरोध · क्षमता जाँच बाँकी। प्रस्ताव आवश्यक छ।')}</p>}
    <RequestSummary part={p}/>
    <Total amount={p.total} guests={p.guests} estimate={!q}/>
    {!p.confirmed_at&&<RequestNotice/>}
    {q&&<QuoteComparison part={p} quote={q}/>}
    {['submitted','revision_requested'].includes(p.status)&&<button className="primary" disabled={op.busy} onClick={()=>review()}>{t('Start review','समीक्षा थाल्नुहोस्')}</button>}
    <div className="row">
      {p.status==='under_review'&&<>
        {p.kind==='saved'&&!p.quotes.some(x=>x.revision===p.revision)&&<button className="primary" disabled={op.busy} onClick={()=>review('allocation')}>{t('Keep published terms · await allocation','उही सर्तमा बाँडफाँट पर्खनुहोस्')}</button>}
        <button className="secondary" disabled={op.busy} onClick={()=>review('quote')}>{t('Mark awaiting quote','प्रस्ताव बाँकी राख्नुहोस्')}</button>
      </>}
      {['under_review','awaiting_quote','quoted'].includes(p.status)&&<Link className="primary" to={path+'/quote'}>{q?t('Revise quote','प्रस्ताव सच्याउनुहोस्'):t('Prepare quote','प्रस्ताव बनाउनुहोस्')}</Link>}
    </div>
    {active&&<details><summary>{t('Clarify or decline','स्पष्ट पार्नुहोस् वा अस्वीकार गर्नुहोस्')}</summary>
      <form onSubmit={e=>{e.preventDefault();op.act(path+'/'+e.nativeEvent.submitter.value,{version:p.version,reason:e.currentTarget.elements.reason.value})}}>
        <label>{t('Reason or question','कारण वा प्रश्न')}<input required name="reason" maxLength={400}/></label>
        <div className="row"><button className="secondary" value="clarify" disabled={op.busy}>{t('Ask for clarification','स्पष्टीकरण माग्नुहोस्')}</button>
          <button className="text-link" value="decline" disabled={op.busy}>{t('Decline request','अनुरोध अस्वीकार')}</button></div>
      </form></details>}
    <RequestComments part={p} op={op}/>
    <RequestTimeline part={p}/>
    {op.error&&<p role="alert">{op.error}</p>}
  </div>
}
