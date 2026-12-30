import {useState,useEffect} from 'react'
import {Link,useParams} from 'react-router'
import {useAccount,useResource} from '../services/auth'
import {closed,preview,requestPath} from '../services/bookings'
import {Status} from '../components/Forms'
import RequestForm from '../components/RequestForm'
import CustomRequest from './CustomRequest'

function Saved({id,request}){
  const {t}=useAccount()
  const saved=useResource('/itineraries/'+id)
  const [source,set]=useState()
  useEffect(()=>{
    if(!saved?.version)return
    let active=true
    const draft={...request?.draft,kind:'saved',itinerary:id,version:saved.version}
    preview(draft).then(data=>{
      if(!active)return
      const excluded=data.parts.filter(p=>request?.parts.some(o=>closed(o)&&o.community_key===p.community_key))
      if(excluded.length)draft.exclude=[...new Set([...(draft.exclude||[]),...excluded.map(p=>p.community_key)])]
      set({...data,draft})
    }).catch(()=>{if(active)set({failed:true})})
    return ()=>{active=false}
  },[id,request,saved])
  if(source?.failed||saved?.failed)return <><p role="alert">{t('Reopen the plan and resolve changed prices, missing costs or unavailable items before requesting.','योजना खोलेर फेरिएको मूल्य, अपूरो खर्च वा अनुपलब्ध सेवा सच्याउनुहोस्।')}</p><Link className="text-link" to={'/itineraries/'+id}>{t('Open plan','योजना खोल्नुहोस्')}</Link></>
  if(!source)return <Status data={null}/>
  return <RequestForm {...{source,request}} initial={source.draft}/>
}
export default function BookingReview({amend=false}){
  const {id}=useParams()
  const request=useResource(amend?requestPath(id):null)
  if(amend&&(!request||request.failed))return <Status data={request}/>
  return request?.kind==='group'?<CustomRequest request={request}/>:<Saved key={id} id={request?.draft.itinerary||id} request={request}/>
}
