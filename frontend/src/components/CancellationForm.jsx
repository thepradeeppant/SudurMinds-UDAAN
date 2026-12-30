import {useAccount} from '../services/auth'
export default function CancellationForm({op,path,label,hint}){
  const {t}=useAccount()
  return <details><summary>{label}</summary>
    {hint&&<p>{hint}</p>}
    <form onSubmit={e=>{
      e.preventDefault()
      const form=e.currentTarget
      if(window.confirm(label+'?'))op.act(path,{reason:form.elements.reason.value},()=>{form.reset();form.closest('details').open=false})
    }}>
      <label>{t('Reason','कारण')}<input name="reason" maxLength={160} required/></label>
      <button className="secondary" disabled={op.busy}>{label}</button>
    </form>
  </details>
}
