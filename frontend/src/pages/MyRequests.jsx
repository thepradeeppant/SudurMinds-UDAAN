import {useState} from 'react'
import {Link} from 'react-router'
import {useAccount,useResource} from '../services/auth'
import {actionable,requestPath} from '../services/bookings'
import {money} from '../services/planner'
import {Status} from '../components/Forms'
import RequestStatus,{RequestNotice} from '../components/RequestStatus'

export default function MyRequests(){
  const {t}=useAccount()
  const data=useResource('/requests')
  const [filter,set]=useState(0)
  const results=data?.requests?.filter(r=>[true,r.parts.some(actionable),!r.closed_at,!!r.closed_at][filter])
  return <div className="rq">
    <div className="row"><h1>{t('My requests','मेरा अनुरोध')}</h1><Link className="primary" to="/requests/new">{t('New group request','नयाँ समूह अनुरोध')}</Link></div>
    <Link className="text-link" to="/itineraries">{t('Request from a saved itinerary','योजनाबाट अनुरोध गर्नुहोस्')} →</Link>
    <div className="rq-tabs">{[t('All','सबै'),t('Action needed','काम बाँकी'),t('Active','सक्रिय'),t('Closed','बन्द')].map((x,i)=><button key={i} aria-pressed={filter===i} onClick={()=>set(i)}>{x}</button>)}</div>
    <Status data={data}/>
    {!results?.length&&data?.requests&&<div className="view-empty">
      <p role="status">{data.requests.length?t('No requests in this view.','यहाँ कुनै अनुरोध छैन।'):t('Start with a saved itinerary or send a group request. Quotes and updates will appear here.','सुरक्षित योजना वा समूह अनुरोधबाट सुरु गर्नुहोस्। प्रस्ताव र परिवर्तन यहाँ देखिनेछन्।')}</p>
      {filter!==0&&<button className="text-link" onClick={()=>set(0)}>{t('Show all requests','सबै अनुरोध देखाउनुहोस्')}</button>}
    </div>}
    {results?.map(r=><article className="rq-box" key={r.id}>
      <div className="row"><Link className="text-link" to={requestPath(r.id)}>{r.reference} →</Link>
        <strong>{r.total==null?t('Needs a quote','प्रस्ताव चाहिन्छ'):money(r.total)}</strong></div>
      <small>{r.kind==='group'?t('Group','समूह'):t('Itinerary','यात्रा योजना')} · {r.reviewed}/{r.parts.length} {t('reviewed','समीक्षा भयो')}</small>
      {r.parts.map(p=><div className="row" key={p.id}><span>{p.date} · {p.community}</span><RequestStatus part={p}/></div>)}
    </article>)}
    <Link className="text-link" to="/trips">{t('Track my trips','यात्रा हेर्नुहोस्')} →</Link>
    <RequestNotice/>
  </div>
}
