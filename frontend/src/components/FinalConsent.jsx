import {useAccount} from '../services/auth'
import {tripPath} from '../services/workflows'
export default function FinalConsent({op}){
  const {t}=useAccount()
  const d=op.data
  return <form className="wf-card" key={d.verification} onSubmit={e=>{
    e.preventDefault()
    op.act(tripPath(d.part_id)+'/consent',{verification:d.verification,agree:true,rules:true})
  }}>
    <label><input type="checkbox" required/> {t('I reviewed the current cultural and photography rules.','मैले हालका सांस्कृतिक र फोटोसम्बन्धी नियम पढें।')}</label>
    <label><input type="checkbox" required/> {t('I agree to these services, quantities, times and final price.','सेवा, परिमाण, समय र अन्तिम मूल्यमा सहमत छु।')}</label>
    <button className="primary" disabled={op.busy}>{t('Confirm booking','बुकिङ पुष्टि गर्नुहोस्')}</button>
  </form>
}
