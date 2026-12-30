import {useAccount} from '../services/auth'
import {dateTime,labels} from '../services/marketplace'
import {money} from '../services/planner'
import {active,waiting,ended} from '../services/workflows'
import {servicePath,canVerify} from '../services/fulfilment'
import ProviderResponse from './ProviderResponse'
import WorkflowStatus from './WorkflowStatus'
import CancellationForm from './CancellationForm'
import DisputeForm from './DisputeForm'

function quantityLabel(i,language,t){
  if(['kg','100g'].includes(i.unit))return i.quantity+' g'
  const unit=t(...labels[i.unit])
  const plural={person:'people',room_night:'rooms per night',person_night:'people per night'}
  return i.quantity+' '+(language==='en'&&i.quantity!==1?(plural[i.unit]||unit+'s'):unit)
}

export default function ServiceCompletion({op,item:i,role}){
  const {t,language}=useAccount()
  const local=role==='coordinator'
  const visitor=role==='traveller'
  const canAct=role==='provider'||(local&&i.assisted)
  const d=op.data
  const live=active.includes(d.state)
  const stamp=op.data.now
  const product=i.category==='product'
  const deliver=canAct&&live&&i.state==='accepted'&&(product||stamp>=i.start_at)
  const receive=live&&i.state==='delivered'&&(visitor||(local&&canVerify(i,stamp)))
  return <section className="wf-card">
    <div className="row"><h3>{i.name||i.title}</h3><WorkflowStatus state={i.state}/></div>
    {visitor&&i.public_provider&&<p>{i.public_provider}</p>}
    {i.actual!=null&&i.actual!==i.quantity&&<p role="status">{t('Quantity differs from the agreement. Raise a dispute for review.','परिमाण फरक छ। समीक्षाका लागि विवाद दर्ता गर्नुहोस्।')}</p>}
    <p>{i.name&&i.title+' · '}{quantityLabel(i,language,t)}{!visitor&&' · '+money(i.amount)}</p>
    <p>{new Intl.DateTimeFormat(language==='ne'?'ne-NP':'en-GB',{dateStyle:'medium',timeStyle:'short',timeZone:'Asia/Kathmandu'}).formatRange(i.start_at*1000,i.end_at*1000)}</p>
    {i.actual!=null&&<strong>{t('Reported quantity','जनाइएको परिमाण')} · {i.actual} / {i.quantity}</strong>}
    {i.response&&<small>{i.response.actor} · {dateTime(i.response.recorded*1000,language)} · {i.response.reference}</small>}
    {local&&['cancelled','no_show'].includes(d.state)&&i.response?.accepted===1&&!d.events.some(x=>x.item_id===i.id&&x.event==='turn_requested')&&<CancellationForm op={op} path={'/coordinator/tasks/'+i.id+'/turn-request'} label={t('Request independent rotation review','स्वतन्त्र पालो समीक्षा माग्नुहोस्')} hint={t('Explain the exception without contact details. The turn stands until approved.','सम्पर्क विवरण बिना कारण बताउनुहोस्। स्वीकृत नभएसम्म पालो कायम रहन्छ।')}/>}
    {canAct&&waiting.includes(d.state)&&i.state==='offered'&&<ProviderResponse op={op} item={i} assisted={local}/>}
    {(deliver||receive)&&<form onSubmit={e=>{
      e.preventDefault()
      const v=Object.fromEntries(new FormData(e.currentTarget))
      if(deliver)v.quantity=Number(v.quantity)
      op.act(servicePath(i.id,deliver?'deliver':'receive'),v)
    }}>
      {deliver&&<label>{t('Actual quantity','वास्तविक परिमाण')}<input name="quantity" type="number" defaultValue={i.quantity} min={1} max={i.quantity} required/></label>}
      {local&&<label>{t('Evidence reference','प्रमाण सन्दर्भ')}<input name="reference" required maxLength={80}/></label>}
      <button disabled={op.busy} className="primary">{receive?t('Confirm receipt','प्राप्ति पुष्टि'):product?t('Ready for pickup','सङ्कलनका लागि तयार'):t('Report delivery','सेवा दिएको जनाउनुहोस्')}</button>
    </form>}
    {canAct&&(live||waiting.includes(d.state))&&['accepted','ready'].includes(i.state)&&stamp<d.starts&&<CancellationForm op={op} path={servicePath(i.id,'withdraw')} label={t('Withdraw from assignment','काम छोड्नुहोस्')}/>}
    {canAct&&live&&stamp>=i.start_at+1800&&['accepted','ready'].includes(i.state)&&<CancellationForm op={op} path={servicePath(i.id,'report-absence')} label={t('Report absence','अनुपस्थिति रिपोर्ट')}/>}
    {(live||['completed','no_show','suspended'].includes(d.state))&&(!ended.includes(i.state)||i.state==='no_show')&&<DisputeForm op={op} item={i}/>}
  </section>
}
