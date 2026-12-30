import {useAccount} from '../services/auth'
import {closed} from '../services/bookings'
import {dateTime} from '../services/marketplace'

export default function RequestComments({part,op}){
  const {t,language}=useAccount()
  return <section>
    <h2>{t('Messages','सन्देश')}</h2>
    {part.comments.map((m,i)=><div className="rq-line" key={i}>
      <small>{m.role==='traveller'?t('Traveller','यात्री'):t('Coordinator','संयोजक')} · {dateTime(m.created_at*1000,language)}</small>
      <p>{m.body}</p>
    </div>)}
    {!closed(part)&&<form onSubmit={e=>{
      e.preventDefault()
      const form=e.currentTarget
      op.act('/request-parts/'+part.id+'/comments',{body:form.elements.body.value},()=>form.reset())
    }}>
      <label>{t('Message for this request only. Leave out private contact details.','यस अनुरोधको सन्देश मात्र। निजी सम्पर्क नलेख्नुहोस्।')}<input name="body" required maxLength={1000}/></label>
      <button disabled={op.busy} className="secondary">{t('Send message','सन्देश पठाउनुहोस्')}</button>
    </form>}
  </section>
}
