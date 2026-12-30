import {useAccount} from '../services/auth'
import {dateTime} from '../services/marketplace'
import {money} from '../services/planner'
import {Line,Total,Pickup} from './RequestSummary'

export default function QuoteComparison({part,quote:q,request,op}){
  const {t,language}=useAccount()
  const url='/quotes/'+q.id+'/'
  const over=request?.total>request?.budget
  return <section className="rq-quote">
    <h2>{t('Quote','प्रस्ताव')} v{q.version}</h2>
    <p>{q.terms.reason}</p>
    <strong>{t('Valid until','मान्य अवधि')} · {dateTime(q.expires_at*1000,language)} {t('Nepal time','नेपाल समय')}</strong>
    {q.items.map((x,i)=><div className="rq-grid" key={i}>
      <div><small>{t('Requested','माग गरिएको')}</small><Line item={part.items[i]}/></div>
      <div><small>{t('Proposed','प्रस्तावित')}</small><Line item={x}/></div>
    </div>)}
    <Pickup terms={q.terms}/>
    {q.terms.fees.map((x,i)=><p key={i}>{x.label} · {money(x.amount)}</p>)}
    {q.terms.includes&&<p>{t('Includes','समावेश')} · {q.terms.includes}</p>}
    {q.terms.excludes&&<p>{t('Excludes','बाहेक')} · {q.terms.excludes}</p>}
    <Total amount={q.total} guests={part.terms.guests}/>
    {op&&request&&<>
      <form onSubmit={e=>{e.preventDefault();op.act(url+'accept',{version:part.version,ack:true,...(over?{budget:request.total}:{})})}}>
        {over&&<label><input type="checkbox" required/> {t('Raise my total request budget from','कुल अनुरोध बजेट बढाउने')} {money(request.budget)} → {money(request.total)}</label>}
        <label><input required type="checkbox"/> {t('I agree to these items, changes, fees and pickup terms.','सामग्री, परिवर्तन, शुल्क र सङ्कलन सर्त स्वीकार्छु।')}</label>
        <button className="primary" disabled={op.busy}>{t('Accept quote','प्रस्ताव स्वीकार्नुहोस्')} v{q.version}</button>
      </form>
      <form onSubmit={e=>{e.preventDefault();op.act(url+'request-revision',{version:part.version,reason:e.currentTarget.elements.reason.value})}}>
        <label>{t('What needs changing?','के परिवर्तन गर्नुपर्छ?')}<input name="reason" maxLength={400} required/></label>
        <div className="row"><button disabled={op.busy} className="secondary">{t('Request revision','संशोधन माग्नुहोस्')}</button>
          <button type="button" disabled={op.busy} className="text-link" onClick={()=>op.act(url+'reject',{version:part.version})}>{t('Reject quote','प्रस्ताव अस्वीकार')}</button></div>
      </form>
    </>}
  </section>
}
