import {useAccount} from '../services/auth'
import {useTasks} from '../services/workflows'
import {Status} from './Forms'
import ConnectionNotice from './ConnectionNotice'
export default function DeliveryStatus(){
  const {t}=useAccount()
  const url='/notifications/deliveries'
  const op=useTasks(url)
  const states={pending:t('Pending','बाँकी'),failed:t('Failed','असफल'),sent:t('Simulated sent','नमुना पठाइयो'),suppressed:t('Skipped','छोडियो')}
  return <details><summary>{t('Simulated deliveries','नमुना सन्देश')}</summary>
    <ConnectionNotice op={op}/><Status data={op.data}/>
    {op.data?.items?.length===0&&<p>{t('No simulated deliveries.','नमुना सन्देश छैन।')}</p>}
    {op.data?.items?.map(d=><div className="row" key={d.id}>
      <strong>{d.channel.toUpperCase()} · {states[d.state]}</strong>
      <span>{t('Attempts','प्रयास')} · {d.attempts}</span>
      {d.state==='failed'&&<button className="secondary" disabled={op.busy} onClick={()=>op.act(url+'/'+d.id+'/retry',{},undefined,'POST',true)}>{t('Retry','फेरि प्रयास')}</button>}
    </div>)}
  </details>
}
