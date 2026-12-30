import {useState} from 'react'
import {useAccount} from '../services/auth'
import {fields,labels} from '../services/finance'
import {entry} from '../services/payments'
import {Field} from './Forms'
import SimulatedPayment from './SimulatedPayment'
export default function PaymentForm({op,x,amount,settlement=false}){
 const {t}=useAccount()
 const [channel,set]=useState('cash')
 const [saved,done]=useState(false)
 return <details><summary>{settlement?t('Record distribution','वितरण लेख्नुहोस्'):t('Record payment','भुक्तानी लेख्नुहोस्')}</summary>
 <form onSubmit={e=>{
  e.preventDefault()
  const form=e.currentTarget
  const data=entry(x,fields(form),settlement)
  op.act(settlement?'/settlements':'/payments',data,()=>{form.reset();set('cash');done(true)})
 }}>
 <Field type="number" name="amount" min=".01" step=".01" max={amount/100} defaultValue={amount/100} label={t('Amount in NPR','रकम रुपैयाँमा')}/>
 <label>{t('Payment method','भुक्तानी विधि')}<select name="channel" value={channel} onChange={e=>set(e.target.value)}>
 {['cash','bank','wallet',...(op.data.simulation?['simulated']:[])].map(k=><option key={k} value={k}>{t(...labels[k])}</option>)}</select></label>
 {channel==='simulated'&&<SimulatedPayment/>}
 <Field name="reference" label={settlement?t('Transfer or assisted receipt reference','वितरण वा सहमति सन्दर्भ'):t('Receipt reference','रसिद सन्दर्भ')}/>
 <p>{t('Keep account numbers and personal information out of references.','खाता र व्यक्तिगत विवरण नराख्नुहोस्।')}</p>
 <button className="primary" disabled={op.busy}>{t('Submit for verification','प्रमाणीकरणमा पठाउनुहोस्')}</button>
 {saved&&<p role="status">{t('Submitted','पेश भयो')}</p>}
 </form></details>
}
