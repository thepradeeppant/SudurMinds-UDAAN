import {useTasks} from '../services/workflows'
import {useAccount} from '../services/auth'
import {Field} from './Forms'
import ConnectionNotice from './ConnectionNotice'
export default function FinancialDelegation(){
 const {t}=useAccount()
 const path='/financial-delegations'
 const op=useTasks(path)
 return <details><summary>{t('Financial delegation','आर्थिक अधिकार')}</summary>
 <ConnectionNotice op={op}/>
 {op.data?.options?.map(x=><form className="wf-card" key={x.member+x.provider} onSubmit={e=>{
  e.preventDefault()
  if(window.confirm(t('Confirm this permission change?','अधिकार परिवर्तन गर्नुहुन्छ?')))op.act(path,{member:x.member,provider:x.provider,...(x.grant_id?{revoke:x.grant_id}:{reference:e.currentTarget.elements.reference.value,days:90})},undefined,'POST',true)
 }}>
 <strong>{x.display_name} · {x.coordinator}</strong>
 {!x.grant_id&&<Field name="reference" label={t('Separate consent reference','छुट्टै सहमति सन्दर्भ')}/>}
 <button className="secondary" disabled={op.busy}>{x.grant_id?t('Revoke','हटाउनुहोस्'):t('Grant for 90 days','९० दिनका लागि दिनुहोस्')}</button>
 </form>)}
 </details>
}
