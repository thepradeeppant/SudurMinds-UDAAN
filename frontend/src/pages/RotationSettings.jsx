import {useParams} from 'react-router'
import {useAccount,useResource} from '../services/auth'
import {communityPath,canConfigure,hours} from '../services/rotation'
import {useOperation} from '../services/bookings'
import {overrides} from '../services/allocations'
import {Action,Status} from '../components/Forms'
import RotationQueue from '../components/RotationQueue'

export default function RotationSettings(){
  const {id}=useParams()
  const {user,t}=useAccount()
  const d=useResource(communityPath(id)+'/allocation-policy')
  const op=useOperation()
  if(!d||d.failed)return <Status data={d}/>
  const {policy,pending,exceptions}=d
  const rules=x=><p>{t('Hold','रोक्का')} · {hours(t,x.hold_hours)} / {t('One extension','एक पटक थप')} · {hours(t,x.extension_hours)}</p>
  return <div className="rq allocation">
    <h1>{t('Rotation and holds','पालो र रोक्का')}</h1>
    <p>{t('Eligible providers with no turns go first, then the least recent turn. Ties use the agreed order. Only provider acceptance moves a turn.','योग्य प्रदायकमा पालो नपाएका पहिले, त्यसपछि सबैभन्दा पुरानो पालो। बराबर हुँदा सहमत क्रम। प्रदायकको स्वीकृतिले मात्र पालो सर्छ।')}</p>
    {policy?rules(policy):<p>{t('No approved policy','स्वीकृत नियम छैन')}</p>}
    {pending&&<section className="rq-box">
      <h2>{t('Proposed rules','प्रस्तावित नियम')}</h2>
      {rules(pending.rules)}
      <p>{pending.names.join(' → ')}</p>
      {Boolean(pending.independent)&&[true,false].map(approve=><Action key={String(approve)} path={'/allocation-policies/'+pending.id+'/review'} values={()=>({approve})} refresh label={approve?t('Approve policy','नियम स्वीकार'):t('Reject policy','नियम अस्वीकार')}/>)}
    </section>}
    {exceptions.map(x=><section key={x.id} className="rq-box">
      <h2>{t('Exception','अपवाद')} · {t(...overrides[x.reason])}</h2><p>{x.provider} × {x.quantity} · {x.note}</p>
      {Boolean(x.independent)&&[true,false].map(approve=><button key={String(approve)} className="secondary" disabled={op.busy} onClick={()=>op.act('/allocation-overrides/'+x.id+'/review',{approve})}>{approve?t('Approve change','स्वीकार'):t('Reject','अस्वीकार')}</button>)}
    </section>)}
    {op.error&&<p role="alert">{op.error}</p>}
    {canConfigure(user,id)&&<RotationQueue {...{id,policy,pending}}/>}
  </div>
}
