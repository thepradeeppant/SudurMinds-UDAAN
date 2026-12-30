import {useAccount} from '../services/auth'
import {useTasks} from '../services/workflows'
import {labels} from '../services/finance'
import {money} from '../services/planner'
import {Field} from '../components/Forms'
import ConnectionNotice from '../components/ConnectionNotice'
export default function PaymentVerification({refresh}){
 const {t}=useAccount()
 const op=useTasks('/financial-reviews')
 return <section>
 <h2>{t('Needs verification','प्रमाणीकरण आवश्यक')}</h2>
 <ConnectionNotice op={op}/>
 {!op.data?.pending?.length&&!op.data?.issues?.length&&<p>{t('No pending reviews','समीक्षा बाँकी छैन')}</p>}
 {op.data?.pending?.map(e=><form key={e.id} className="wf-card" onSubmit={ev=>{
  ev.preventDefault()
  op.act('/payments/'+e.id+'/verify',{approve:ev.nativeEvent.submitter.value==='yes',evidence:ev.currentTarget.elements.evidence.value},refresh)
 }}>
 <strong>{e.order} · {t(...labels[e.kind])} · {money(e.amount)}</strong>
 <p>{t(...labels[e.method])} · {e.reference} {e.note}</p>
 <Field name="evidence" label={t('Verification reference','प्रमाणीकरण सन्दर्भ')}/>
 <div className="row"><button value="yes" className="primary" disabled={op.busy}>{t('Verify receipt','रसिद प्रमाणित गर्नुहोस्')}</button>
 <button value="no" className="secondary" disabled={op.busy}>{t('Reject','अस्वीकार')}</button></div></form>)}
 {op.data?.issues?.map(x=><form className="wf-card" key={x.issue} onSubmit={e=>{e.preventDefault();op.act('/financial-reviews/'+x.earning,{issue:x.issue,reason:e.currentTarget.elements.reason.value},refresh)}}>
 <strong>{x.order}</strong><p>{x.reason}</p>
 <Field name="reason" label={t('Resolution','समाधान')}/>
 <button className="secondary" disabled={op.busy}>{t('Close review','समीक्षा बन्द')}</button></form>)}
 </section>
}
