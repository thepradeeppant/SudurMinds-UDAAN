import { useState } from 'react'
import { Navigate } from 'react-router'
import { Status } from '../components/Forms'
import { useAccount, useResource } from '../services/auth'

export default function Audit(){
  const {user,t,language}=useAccount()
  const [id,set]=useState('')
  const list=user.memberships.filter(m=>m.role==='coordinator'&&m.status==='active')
  const community=list.find(m=>m.community===id)?.community||list[0]?.community
  const data=useResource(user.is_admin?'/audit-events':community?'/audit-events?community='+community:null)
  if(!user.is_admin&&!community)return <Navigate to="/account" replace/>
  return <>
    <h1>{t('Activity log','गतिविधि विवरण')}</h1>
    {!user.is_admin&&<label>{t('Community','समुदाय')}<select value={community} onChange={e=>set(e.target.value)}>
      {list.map(m=><option value={m.community} key={m.community}>{m['name_'+language]}</option>)}
    </select></label>}
    <Status data={data}/>
    {data?.events?.length===0&&<p>{t('No events yet.','अहिलेसम्म कुनै गतिविधि छैन।')}</p>}
    {data?.events?.map((event,i)=><div className="audit" key={i}>
      <div className="row"><strong>{event.action}</strong>
        {event.outcome==='success'?t('Completed','सम्पन्न'):t('Denied','अस्वीकृत')}
        <time>{new Date(event.created_at*1000).toLocaleString(language,{timeZone:'Asia/Kathmandu'})}</time>
      </div>
      {event.actor&&<small>{t('Actor','कर्ता')} · {event.actor}</small>}
      {event.target&&<small>{t('Record','अभिलेख')} · {event.target}</small>}
    </div>)}
  </>
}
