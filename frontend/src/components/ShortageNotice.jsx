import {useAccount} from '../services/auth'
export default function ShortageNotice({data:d}){
  const {t}=useAccount()
  if(!d.plan){
    if(!['partially_held','reallocate','expired'].includes(d.state))return null
    return <div role="status" className="rq-note">
      {d.items.map(i=>{
        const left=i.quantity-d.held.filter(x=>x.position===i.position).reduce((n,x)=>n+x.quantity,0)
        return left>0&&<p key={i.position}>{i.title} · {left} {t('still needed','थप आवश्यक')}</p>
      })}
      {t('Recalculate to check current supply.','हालको आपूर्ति जाँच्न फेरि गणना गर्नुहोस्।')}
    </div>
  }
  if(d.plan.unresolved)return <p role="alert">{t('Complete matching or review the calculation limit before holding work. A full solution has not been verified.','मापदण्ड वा गणना सीमा जाँच्नुहोस्। पूरा आपूर्ति प्रमाणित भएको छैन।')}</p>
  if(!d.plan.missing)return null
  return <div className="rq-note" role="status"><strong>{t('Supply is incomplete','आपूर्ति अपूरो छ')}</strong>
    {d.plan.items.filter(x=>x.missing>0).map(x=><p key={x.position}>{d.items.find(i=>i.position===x.position).title} · {x.missing} {t('still needed','थप आवश्यक')}</p>)}
    {t('Full approval is blocked. Find more supply or request revised terms.','पूरा स्वीकृति रोकिएको छ। थप आपूर्ति खोज्नुहोस् वा सर्त सच्याउनुहोस्।')}
  </div>
}
