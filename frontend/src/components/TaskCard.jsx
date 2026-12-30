import {Link} from 'react-router'
import {useState} from 'react'
import {useAccount} from '../services/auth'
import {dateTime} from '../services/marketplace'
import {money} from '../services/planner'
import {tripPath,urgent,ended,useTasks} from '../services/workflows'
import {taskPath} from '../services/providerTasks'
import WorkflowStatus from './WorkflowStatus'
import ConnectionNotice from './ConnectionNotice'
import {Status} from './Forms'

function nextStep(t,role,state,items){
  if(role==='provider')return t('Review the details and accept or decline.','विवरण हेरेर स्वीकार वा अस्वीकार गर्नुहोस्।')
  if(role==='coordinator'){
    if(['reallocate','shortage'].includes(state))return t('Check the gap and recalculate the allocation.','अपुग परिमाण जाँचेर फेरि बाँड्नुहोस्।')
    if(state==='responses')return t('Check provider replies and outstanding offers.','प्रदायकको जवाफ र बाँकी प्रस्ताव जाँच्नुहोस्।')
    if(state==='verification')return t('Verify the assignments and booking terms.','जिम्मेवारी र बुकिङका सर्त जाँच्नुहोस्।')
    return t('Review the latest service updates.','सेवाको पछिल्लो अवस्था जाँच्नुहोस्।')
  }
  if(state==='consent')return t('Check the final price and community rules before confirming.','पुष्टि गर्नुअघि अन्तिम मूल्य र समुदायका नियम हेर्नुहोस्।')
  if(state==='reconfirm')return t('Reconfirm your visit.','आफ्नो भ्रमण फेरि पुष्टि गर्नुहोस्।')
  return items?.some(i=>i.state==='ready')?t('Check your pickup details.','सङ्कलनको विवरण हेर्नुहोस्।'):t('Review the delivered service.','प्राप्त सेवा जाँच्नुहोस्।')
}

export default function TaskCard({role,path,title}){
  const {t,language}=useAccount()
  const op=useTasks(path)
  const [filter,set]=useState('all')
  const provider=role==='provider'
  const local=role==='coordinator'
  const groups=[['all',t('All','सबै')],['urgent',t('Needs action','काम बाँकी')],['today',t('Today','आज')],['upcoming',t('Upcoming','आगामी')],['completed',t('Completed','सम्पन्न')],['closed',t('Closed','बन्द')]]
  const day=s=>Math.floor((s+20700)/86400)
  const list=(op.data?.items||[]).map(d=>{
    const state=d.task?.state||d.state
    const starts=d.task?.start_at||d.starts
    const group=state==='completed'?'completed':ended.includes(state)||state==='revised'?'closed':day(starts)===day(op.data?.now)?'today':'upcoming'
    return {d,state,starts,group,priority:!!urgent(d,role)&&!['completed','closed'].includes(group)}
  }).sort((a,b)=>Number(b.priority)-Number(a.priority)||a.starts-b.starts)
  const has=(x,key)=>key==='all'||(key==='urgent'?x.priority:key===x.group)
  const shown=list.filter(x=>has(x,filter))
  return <div className="rq wf">
    <p className="eyebrow">{t('Nepal time','नेपाल समय')}</p>
    <h1>{title}</h1>
    <div className="row"><Link className="text-link" to="/disputes">{t('Disputes','विवाद')}</Link>
      {!provider&&<Link className="text-link" to={local?'/coordinator/requests':'/requests'}>{local?t('Coordinator inbox','संयोजकको इनबक्स'):t('My requests','मेरा अनुरोध')}</Link>}</div>
    <ConnectionNotice op={op}/>
    <Status data={op.data}/>
    <div className="rq-tabs">{groups.map(([key,name])=><button key={key} aria-pressed={filter===key} onClick={()=>set(key)}>{name} · {list.filter(x=>has(x,key)).length}</button>)}</div>
    {op.data?.items&&!shown.length&&<div className="view-empty">
      <p role="status">{list.length?t('No tasks in this view.','यहाँ कुनै कार्य छैन।')
        :provider?t('Your assignments will appear here.','तपाईंका जिम्मेवारी यहाँ देखिनेछन्।')
        :local?t('Orders appear here once work is assigned.','काम बाँडिएपछि अर्डर यहाँ देखिनेछन्।')
        :t('Track trips here once providers receive the work. Until then, follow your request.','प्रदायकले काम पाएपछि यात्रा यहाँ देखिन्छ। त्यसअघि अनुरोध हेर्नुहोस्।')}</p>
      {list.length?<button className="text-link" onClick={()=>set('all')}>{t('Show all','सबै देखाउनुहोस्')}</button>
        :provider?<Link className="text-link" to="/provider">{t('Review my services','मेरो सेवा हेर्नुहोस्')} →</Link>
        :<Link className="text-link" to={local?'/coordinator/requests':'/requests'}>{t('Check requests','अनुरोध हेर्नुहोस्')} →</Link>}
    </div>}
    {shown.map(({d,state,starts,priority})=>{
      const to=provider?taskPath(d.task.id):tripPath(d.part_id,local)
      return <article key={to} className={'wf-card '+(priority?'urgent':'')}>
        <div className="row"><small>{d.reference}</small><WorkflowStatus state={state}/></div>
        <h2><Link className="text-link" to={to}>{d.task?.title||d.community} →</Link></h2>
        <p>{dateTime(starts*1000,language)} {provider&&' · '+d.community}</p>
        {provider&&<p>{d.task.quantity} × {d.task.title} · {money(d.task.amount)}</p>}
        {d.items?.some(i=>i.state==='offered')&&<p>{d.items.filter(i=>i.state==='offered').length} {t('provider replies pending','प्रदायकको जवाफ बाँकी')}</p>}
        {priority&&<div className="wf-action"><strong>{t('Needs action','काम बाँकी')}</strong> · {nextStep(t,role,state,d.items)}</div>}
      </article>
    })}
  </div>
}
