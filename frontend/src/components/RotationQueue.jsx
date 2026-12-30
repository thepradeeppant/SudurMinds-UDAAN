import {useState} from 'react'
import {useAccount,useResource} from '../services/auth'
import {communityPath} from '../services/rotation'
import {Action,Field,Status} from './Forms'

export default function RotationQueue({id,policy,pending}){
  const {t}=useAccount()
  const data=useResource(communityPath(id)+'/rotation')
  const [order,set]=useState(policy?.order||[])
  if(!data||data.failed)return <Status data={data}/>
  const providers=new Map(data.queue.map(x=>[x.public_id,x.display_name]))
  const sorted=[...new Set([...order,...providers.keys()])]
  function move(i,delta){
    const next=sorted.slice()
    next.splice(i+delta,0,...next.splice(i,1))
    set(next)
  }
  return <>
    <h2>{t('Turn history by specification','मापदण्ड अनुसार पालो')}</h2>
    {data.queue.map((x,i)=><div key={i} className="row"><strong>{x.specification} · {x.display_name}</strong><span>{x.last_turn?'#'+x.last_turn:t('No previous turn','पहिले पालो पाएको छैन')}</span></div>)}
    {!pending&&<details><summary>{t('Propose rotation rules','पालो नियम प्रस्ताव गर्नुहोस्')}</summary>
      <Action path={communityPath(id)+'/allocation-policy'} label={t('Send for independent review','स्वतन्त्र समीक्षामा पठाउनुहोस्')} refresh
        values={v=>({order:sorted,hold_hours:+v.hold,extension_hours:+v.extension})}>
        <Field type="number" min={1} max={24} name="hold" defaultValue={policy?.hold_hours||24} label={t('Hold hours','रोक्का घण्टा')}/>
        <Field type="number" min={1} max={24} name="extension" defaultValue={policy?.extension_hours||24} label={t('One extension in hours','एक पटक थप घण्टा')}/>
        <h3>{t('Order for ties','बराबर हुँदा क्रम')}</h3>
        {sorted.map((k,i)=><div key={k} className="row"><span>{i+1}. {providers.get(k)}</span>
          {[-1,1].map(n=><button key={n} type="button" disabled={!sorted[i+n]} className="secondary" onClick={()=>move(i,n)} aria-label={providers.get(k)+' '+(n<0?t('up','माथि'):t('down','तल'))}>{n<0?'↑':'↓'}</button>)}
        </div>)}
      </Action>
    </details>}
  </>
}
