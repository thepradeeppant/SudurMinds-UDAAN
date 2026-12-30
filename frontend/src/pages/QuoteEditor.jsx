import {useState} from 'react'
import {Link,useNavigate,useParams} from 'react-router'
import {useAccount,useResource} from '../services/auth'
import {alternatives,inboxPath,useOperation} from '../services/bookings'
import {currentQuote,quoteTotal,scaled} from '../services/quotations'
import {clock,labels,paisa} from '../services/marketplace'
import {minute} from '../services/planner'
import {Status} from '../components/Forms'
import {Line,Total} from '../components/RequestSummary'
import {PickupFields} from '../components/PickupPreferences'

function Editor({part:p}){
  const {t}=useAccount()
  const q=currentQuote(p)
  const navigate=useNavigate()
  const op=useOperation()
  const [items,set]=useState((q||p).items.map(({quantity,price,substitution,description,start})=>({quantity,price,substitution,description,start})))
  const [fees,change]=useState(q?.terms.fees||[])
  const v=q?.terms||p.terms
  const [pickup,choose]=useState(v.place?{pickup:v.pickup,pickup_start:v.pickup_start,pickup_end:v.pickup_end}:{})
  const path=inboxPath(p.id)
  function submit(e){
    e.preventDefault()
    const fields=Object.fromEntries(new FormData(e.currentTarget))
    const url=q?'/coordinator/quotes/'+q.id+'/revise':path+'/quotes'
    op.act(url,{version:p.version,items,fees,...pickup,...fields},()=>navigate(path,{replace:true}))
  }
  return <div className="rq">
    <Link className="text-link" to={path}>← {p.reference}</Link>
    <h1>{q?t('Revise quote','प्रस्ताव सच्याउनुहोस्'):t('Prepare quote','प्रस्ताव बनाउनुहोस्')}</h1>
    <p>{t('Expires in 24 hours or at the earlier service cutoff. All changes require traveller agreement.','२४ घण्टा वा त्यसअघि सेवा अनुरोधको समय सकिँदा प्रस्तावको म्याद सकिन्छ। प्रत्येक परिवर्तन यात्रीले स्वीकार्नुपर्छ।')}</p>
    <form onSubmit={submit}>
      {items.map((x,i)=>{
        const original=p.items[i]
        const edit=patch=>set(items.map((y,n)=>n===i?{...y,...patch}:y))
        return <fieldset className="rq-box" key={i}>
          <legend>{original.title}</legend>
          <Line item={original}/>
          <div className="rq-grid">
            <label>{t('Quantity','परिमाण')} {scaled(original.unit)>1?'(g)':''}<input type="number" required disabled={!p.terms.partial} min="0" max={original.quantity} value={x.quantity} onChange={e=>edit({quantity:Number(e.target.value)})}/></label>
            <label>NPR / {t(...labels[original.unit])}<input type="number" step="0.01" min="0" required value={x.price==null?'':x.price/100} onChange={e=>edit({price:e.target.value===''?null:paisa(e.target.value)})}/></label>
          </div>
          {!!p.terms.alternatives.length&&<label>{t('Alternative','विकल्प')}<select value={x.substitution||''} onChange={e=>edit({substitution:e.target.value,description:'',start:original.start})}>
            <option value="">{t('As requested','मागअनुसार')}</option>
            {p.terms.alternatives.map(k=><option key={k} value={k}>{t(...alternatives[k])}</option>)}
          </select></label>}
          {x.substitution==='time'&&<label>{t('Proposed time','प्रस्तावित समय')}<input type="time" required value={clock(x.start)} onChange={e=>edit({start:minute(e.target.value)})}/></label>}
          {x.substitution&&<label>{t('Describe the alternative','विकल्पको विवरण')}<input required maxLength={200} value={x.description} onChange={e=>edit({description:e.target.value})}/></label>}
        </fieldset>
      })}
      {v.place&&<PickupFields data={pickup} set={patch=>choose({...pickup,...patch})} points={p.points}/>}
      {fees.map((f,i)=>{
        const edit=patch=>change(fees.map((y,n)=>n===i?{...y,...patch}:y))
        return <div className="rq-grid" key={i}>
          <label>{t('Fee description','शुल्क विवरण')}<input required maxLength={80} value={f.label} onChange={e=>edit({label:e.target.value})}/></label>
          <label>NPR<input type="number" min="0" step="0.01" required value={f.amount/100} onChange={e=>edit({amount:paisa(e.target.value)})}/></label>
          <button type="button" className="text-link" onClick={()=>change(fees.filter((_,n)=>n!==i))}>{t('Remove fee','शुल्क हटाउनुहोस्')}</button></div>
      })}
      {fees.length<10&&<button type="button" className="secondary" onClick={()=>change([...fees,{label:'',amount:0}])}>{t('Add fee','शुल्क थप्नुहोस्')}</button>}
      <label>{t('Includes','समावेश')}<input name="includes" maxLength={400} defaultValue={q?.terms.includes}/></label>
      <label>{t('Excludes','बाहेक')}<input name="excludes" maxLength={400} defaultValue={q?.terms.excludes}/></label>
      <label>{t('Reason for these terms','सर्तको कारण')}<input name="reason" maxLength={400} required/></label>
      <Total amount={items.some(x=>x.price==null)?null:quoteTotal(items.map((x,i)=>({...x,unit:p.items[i].unit})),fees)} guests={p.guests}/>
      {op.error&&<p role="alert">{op.error}</p>}
      <button disabled={op.busy} className="primary">{t('Send quote','प्रस्ताव पठाउनुहोस्')}</button>
    </form>
  </div>
}
export default function QuoteEditor(){
  const {id}=useParams()
  const p=useResource(inboxPath(id))
  return !p||p.failed?<Status data={p}/>:<Editor key={id} part={p}/>
}
