import {useAccount} from '../services/auth'
import PaymentReceipt from './PaymentReceipt'
import RefundForm from './RefundForm'
export default function PaymentHistory({op,x,local}){
 const {t}=useAccount()
 return x.events.length?<details><summary>{t('Receipts and adjustments','रसिद र समायोजन')} · {x.events.length}</summary>
 {x.events.map(e=><div key={e.id}><PaymentReceipt event={e}/>{local&&<RefundForm event={e} x={x} op={op}/>}</div>)}</details>:<p>{t('No payments yet','भुक्तानी बाँकी')}</p>
}
