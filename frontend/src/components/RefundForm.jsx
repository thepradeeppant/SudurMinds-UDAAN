import {useAccount} from '../services/auth'
import {Field} from './Forms'
import {fields,paisa} from '../services/finance'
export default function RefundForm({event,x,op}){
 const {t}=useAccount()
 if(!event.approved||event.kind==='reverse')return null
 return <details><summary>{t('Refund or reverse','फिर्ता वा उल्टाउनुहोस्')}</summary>
 <form onSubmit={e=>{
  e.preventDefault()
  const v=fields(e.currentTarget)
  const reverse=e.nativeEvent.submitter.value==='reverse'
  if(reverse){delete v.amount;delete v.earning}
  else{v.amount=paisa(v.amount);if(!v.earning)delete v.earning}
  if(window.confirm(t('Send this adjustment for independent review?','स्वतन्त्र समीक्षामा पठाउनुहुन्छ?')))op.act('/payments/'+event.id+(reverse?'/reverse':'/refunds'),v)
 }}>
 {event.kind==='payment'&&<>
 <label>{t('Apply refund to','फिर्ताको दायरा')}<select name="earning"><option value={x.id}>{t('This share','यो हिस्सा')}</option><option value="">{t('Whole payment proportionally','पूरै भुक्तानीको अनुपातमा')}</option></select></label>
 <Field label={t('Refund amount in NPR','फिर्ता रकम')} name="amount" type="number" step=".01" min=".01" required={false}/></>}
 <Field label={t('Adjustment reference','समायोजन सन्दर्भ')} name="reference"/>
 <Field label={t('Reason','कारण')} name="reason"/>
 <div className="row">{event.kind==='payment'&&<button className="secondary" value="refund" disabled={op.busy}>{t('Request refund','फिर्ता माग्नुहोस्')}</button>}
 <button className="secondary" value="reverse" disabled={op.busy}>{t('Reverse entire entry','पूरै अभिलेख उल्टाउनुहोस्')}</button></div>
 </form></details>
}
