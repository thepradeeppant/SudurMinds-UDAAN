import {useState} from 'react'
import {useAccount} from '../services/auth'
import {dateTime} from '../services/marketplace'
import {responsePath,reasons,nepaliTime} from '../services/providerTasks'
import AssistedResponse from './AssistedResponse'
export default function ProviderResponse({item,op,assisted=false}){
  const {t,language}=useAccount()
  const [decline,set]=useState(false)
  return <form onSubmit={e=>{
    e.preventDefault()
    const v=Object.fromEntries(new FormData(e.currentTarget))
    if(assisted)v.responded=Math.max(item.created_at,nepaliTime(v.responded))
    op.act(responsePath(item.id,assisted),{...v,accept:!decline})
  }}>
    <strong>{t('Reply by','जवाफ समय')} · {dateTime(Math.min(item.expires_at,op.data.deadline)*1000,language)}</strong>
    {assisted&&<AssistedResponse item={item} stamp={op.data.now}/>}
    {decline&&<label>{t('Decline reason','अस्वीकारको कारण')}<select name="reason" required><option value="">—</option>
      {Object.entries(reasons).map(([k,v])=><option key={k} value={k}>{t(...v)}</option>)}</select></label>}
    <div className="row">
      <button className="primary" disabled={op.busy}>{decline?t('Confirm decline','अस्वीकार पुष्टि'):t('Accept assignment','काम स्वीकार्नुहोस्')}</button>
      <button className="secondary" type="button" disabled={op.busy} onClick={()=>set(!decline)}>{decline?t('Back','पछाडि'):t('Decline','अस्वीकार')}</button>
    </div>
  </form>
}
