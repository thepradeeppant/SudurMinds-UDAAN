import {useAccount} from '../services/auth'
import {pickupPath} from '../services/pickup'

export default function PickupVerification({op,items}){
  const {t}=useAccount()
  return <form className="wf-card" onSubmit={e=>{
    e.preventDefault()
    const form=e.currentTarget
    const v=new FormData(form)
    const lines=Object.fromEntries(items.map(i=>[i.id,Number(v.get(i.id))]).filter(([,n])=>n>0))
    op.act(pickupPath(op.data.part_id,true),{code:v.get('code'),lines},()=>form.reset())
  }}>
    <label>{t('Collection code','सङ्कलन कोड')}<input required name="code" inputMode="numeric" autoComplete="off" pattern="[0-9]{8}" maxLength={8}/></label>
    {items.map(i=><label key={i.id}>{i.title} · {i.name}<input type="number" name={i.id} required min={0} max={i.actual} defaultValue={i.actual}/></label>)}
    <small>{t('Set zero to leave a share for later. Smaller amounts flag a discrepancy.','पछि लिन शून्य राख्नुहोस्। कम परिमाणमा फरक देखाइन्छ।')}</small>
    <button className="primary" disabled={op.busy}>{t('Verify collection','सङ्कलन प्रमाणित गर्नुहोस्')}</button>
  </form>
}
