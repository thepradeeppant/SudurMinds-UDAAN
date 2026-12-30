import {useAccount} from '../services/auth'
import {overrides} from '../services/allocations'
export default function AllocationOverride({line,op}){
  const {t}=useAccount()
  return <details><summary>{t('Change allocation','बाँडफाँट बदल्नुहोस्')}</summary>
    <form onSubmit={e=>{
      e.preventDefault()
      const v=Object.fromEntries(new FormData(e.currentTarget))
      op.send('override',{...v,position:line.position,quantity:Number(v.quantity)})
    }}>
      <label>{t('Prioritize provider','प्राथमिक प्रदायक')}<select name="listing" required>{line.choices.map((c,i)=><option key={i} value={c.listing}>{c.name} · {c.available}</option>)}</select></label>
      <label>{t('Quantity','परिमाण')}<input name="quantity" type="number" min="1" required/></label>
      <label>{t('Reason','कारण')}<select name="reason">{Object.entries(overrides).map(([key,name])=><option key={key} value={key}>{t(...name)}</option>)}</select></label>
      <label>{t('Explain the change','कारण खुलाउनुहोस्')}<input name="note" required maxLength={300}/></label>
      <small>{t('Exceptions and conflicts of interest need independent approval.','अपवाद र स्वार्थ बाझिने अवस्थामा स्वतन्त्र स्वीकृति चाहिन्छ।')}</small>
      <button className="secondary" disabled={op.busy}>{t('Submit change','परिवर्तन पठाउनुहोस्')}</button>
    </form>
  </details>
}
