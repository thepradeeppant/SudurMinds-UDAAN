import {useAccount} from '../services/auth'
import {duration,pointId} from '../services/journey'
import {local} from '../services/marketplace'
export default function JourneySummary({data,update,limit,scope,max}){
  const {t,language}=useAccount()
  const ids=data.selected
  function move(i,j){
    const order=[...ids]
    order.splice(j,0,...order.splice(i,1))
    update(order)
  }
  return <section className="journey-summary" aria-label={t('Journey summary','यात्रा सारांश')}>
    <div className="stats" aria-live="polite">
      {[[t('Direct drive','सीधा यात्रा'),data.baseline],[t('Extra driving','थप यात्रा'),data.extra],[t('Total driving','कुल यात्रा'),data.total]].map(([label,n])=><div key={label}>{label}<strong>{duration(n,t)}</strong></div>)}
      <div>{t('Selected stops','बिसौनी')}<strong>{ids.length} / {max}</strong></div>
    </div>
    {!!ids.length&&<>
      <p>{t('Driving only. Activity and waiting times are separate.','सवारीको समय मात्र। गतिविधि र प्रतीक्षाको समय छुट्टै छ।')}</p>
      {!data.within&&<p role="alert">{t('Over the limit. Remove a stop, reorder or increase your limit.','सीमा नाघ्यो। बिसौनी हटाउनुहोस्, क्रम मिलाउनुहोस् वा सीमा बढाउनुहोस्।')} {scope==='trip'&&duration(data.extra-limit*60,t)}</p>}
      <ol>{ids.map((id,i)=>{
        const item=data.matches.find(x=>pointId(x)===id)
        const name=local(item.community,language).title
        return <li key={id}><strong>{i+1}. {name}</strong>
          <button aria-label={t('Move up ','माथि ')+name} disabled={!i} onClick={()=>move(i,i-1)}>↑</button>
          <button aria-label={t('Move down ','तल ')+name} disabled={i===ids.length-1} onClick={()=>move(i,i+1)}>↓</button>
          <button aria-label={t('Remove ','हटाउनुहोस् ')+name} onClick={()=>update(ids.filter(k=>k!==id))}>×</button>
        </li>
      })}</ol>
      {ids.length>1&&<button className="secondary" onClick={()=>update(ids,'suggest-order')}>{t('Suggest order','क्रम सुझाव')}</button>}
    </>}
  </section>
}
