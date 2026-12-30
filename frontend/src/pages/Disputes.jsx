import {useAccount} from '../services/auth'
import {useTasks} from '../services/workflows'
import {resolvePath} from '../services/disputes'
import ConnectionNotice from '../components/ConnectionNotice'
import {Status} from '../components/Forms'

export default function Disputes(){
  const {t}=useAccount()
  const op=useTasks('/disputes')
  return <div className="wf rq">
    <h1>{t('Disputes','विवाद')}</h1>
    <ConnectionNotice op={op}/><Status data={op.data}/>
    {op.data?.items?.length===0&&<p>{t('No disputes.','विवाद छैन।')}</p>}
    {op.data?.items?.map(x=><section key={x.id} className="wf-card">
      <h2>{x.title} · {x.reference}</h2>
      <strong>{x.resolved?t('Resolved','समाधान भयो'):x.escalated?t('Administrator review','प्रशासक समीक्षा'):t('Local review','स्थानीय समीक्षा')}</strong>
      <p>{x.reason}</p><p>{x.outcome}</p>
      {!x.resolved&&(x.can_resolve||(!x.escalated&&x.can_escalate))&&<form onSubmit={e=>{
        e.preventDefault()
        op.act(resolvePath(x.id),{reason:e.currentTarget.elements.reason.value,escalate:e.nativeEvent.submitter.value==='escalate'})
      }}>
        <label>{t('Reason or outcome','कारण वा नतिजा')}<input name="reason" required maxLength={300}/></label>
        <div className="row">
          {x.can_resolve&&<button className="primary" disabled={op.busy} value="resolve">{t('Resolve','समाधान गर्नुहोस्')}</button>}
          {!x.escalated&&x.can_escalate&&<button className="secondary" disabled={op.busy} value="escalate">{t('Escalate to administrator','प्रशासकलाई पठाउनुहोस्')}</button>}
        </div>
      </form>}
    </section>)}
  </div>
}
