import {useEffect,useState} from 'react'
import {useAccount} from '../services/auth'
import {dateTime} from '../services/marketplace'
import {readyItems,pickupPath} from '../services/pickup'
import PickupVerification from '../components/PickupVerification'
export default function ProductPickup({local,op}){
  const {t,language}=useAccount()
  const [token,show]=useState(null)
  const d=op.data
  const items=readyItems(d.items,d.now)
  useEffect(()=>{
    if(!token)return
    const timer=setTimeout(()=>show(null),Math.max(0,token.expires*1000-Date.now()))
    return ()=>clearTimeout(timer)
  },[token])
  if(!items.length)return null
  return <section><h2>{t('Product collection','उत्पादन सङ्कलन')}</h2>
    {local?<PickupVerification op={op} items={items}/>:<>
      <p>{t('Show this single-use code only at pickup. A new code replaces the previous one.','यो एक पटकको कोड सङ्कलनमा मात्रै देखाउनुहोस्। नयाँ कोडले पहिलेको कोड हटाउँछ।')}</p>
      {token&&token.version===d.version&&<div role="status"><strong className="wf-code">{token.code}</strong> · {dateTime(token.expires*1000,language)}</div>}
      <button className="secondary" disabled={op.busy} onClick={()=>op.act(pickupPath(d.part_id,false),{},r=>show({...r,version:d.version}))}>{t('Get collection code','सङ्कलन कोड लिनुहोस्')}</button>
    </>}
  </section>
}
