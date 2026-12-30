import {useAccount} from '../services/auth'
import {Field} from './Forms'
export default function CorrectionForm({op,x}){
 const {t}=useAccount()
 return x.blocked?<p>{t('Under review','समीक्षामा')}</p>:<details><summary>{t('Report a discrepancy','फरक विवरण जनाउनुहोस्')}</summary>
 <form onSubmit={e=>{e.preventDefault();op.act('/financial-reviews/'+x.id,{reason:e.currentTarget.elements.reason.value})}}>
 <Field label={t('Reason without contact information','सम्पर्क विवरण बिना कारण')} name="reason" maxLength={200}/>
 <button className="secondary" disabled={op.busy}>{t('Request correction','सुधार माग्नुहोस्')}</button></form></details>
}
