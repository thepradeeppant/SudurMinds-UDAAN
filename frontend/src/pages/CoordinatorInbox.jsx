import {useState} from 'react'
import {Link} from 'react-router'
import {useAccount,useResource} from '../services/auth'
import {states,inboxPath} from '../services/bookings'
import {Status} from '../components/Forms'
import RequestStatus from '../components/RequestStatus'

export default function CoordinatorInbox(){
  const {t}=useAccount()
  const data=useResource('/coordinator/requests')
  const [query,search]=useState('')
  const [state,set]=useState('')
  const [type,choose]=useState('')
  const parts=data?.parts||[]
  const filters=[['submitted',t('New','नयाँ')],['under_review',t('Under review','समीक्षामा')],['quoted',t('Awaiting reply','जवाफ बाँकी')],['late',t('Overdue','ढिलो')]]
  const matches=(x,k)=>k==='late'?x.overdue:k===x.status
  const results=parts.filter(p=>(!state||matches(p,state))&&(!type||type===p.kind)&&p.reference.includes(query.trim().toUpperCase()))
  return <div className="rq">
    <h1>{t('Coordinator inbox','संयोजकको इनबक्स')}</h1>
    <p>{t('Aim to reply in 24 hours and resolve in 48 hours.','२४ घण्टामा जवाफ र ४८ घण्टामा निर्णय गर्ने लक्ष्य।')}</p>
    <Status data={data}/>
    <div className="rq-tabs">{filters.map(([k,name])=><button key={k} aria-pressed={state===k} onClick={()=>set(k===state?'':k)}>{name} · {parts.filter(x=>matches(x,k)).length}</button>)}</div>
    <div className="rq-grid">
      <label>{t('Reference','सन्दर्भ')}<input type="search" value={query} onChange={e=>search(e.target.value)}/></label>
      <label>{t('Status','अवस्था')}<select value={state} onChange={e=>set(e.target.value)}><option value="">{t('All','सबै')}</option>
        {Object.entries(states).map(([k,v])=><option value={k} key={k}>{t(...v)}</option>)}<option value="late">{t('Overdue','ढिलो')}</option></select></label>
      <label>{t('Type','प्रकार')}<select value={type} onChange={e=>choose(e.target.value)}><option value="">{t('All','सबै')}</option><option value="saved">{t('Itinerary','योजना')}</option><option value="group">{t('Group','समूह')}</option></select></label>
    </div>
    {!results.length&&data?.parts&&<div className="view-empty">
      <p role="status">{parts.length?t('No matching requests.','अनुरोध भेटिएन।'):t('New requests for your community will appear here.','तपाईंको समुदायका नयाँ अनुरोध यहाँ देखिनेछन्।')}</p>
      {(query||state||type)&&<button className="text-link" onClick={()=>{search('');set('');choose('')}}>{t('Clear filters','फिल्टर हटाउनुहोस्')}</button>}
    </div>}
    {results.map(p=><article key={p.id} className="rq-box">
      <div className="row"><Link className="text-link" to={inboxPath(p.id)}>{p.reference} →</Link><RequestStatus part={p}/></div>
      <p>{p.community} · {p.date} · {p.guests} {t('travellers','यात्री')} {p.overdue&&t('· Overdue','· ढिलो')}</p>
    </article>)}
  </div>
}
