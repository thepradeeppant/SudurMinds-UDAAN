import {useAccount} from '../services/auth'
export default function DisputeForm({op,item}){
  const {t}=useAccount()
  return <details><summary>{t('Report a problem','समस्या बताउनुहोस्')}</summary>
    <form onSubmit={e=>{e.preventDefault();op.act('/disputes',{item:item.id,reason:e.currentTarget.elements.reason.value})}}>
      <label>{t('What happened? Omit personal details.','के भयो? निजी विवरण नराख्नुहोस्।')}<input name="reason" required maxLength={300}/></label>
      <button className="secondary" disabled={op.busy}>{t('Open dispute','विवाद खोल्नुहोस्')}</button>
    </form>
  </details>
}
