import {useAccount} from '../services/auth'
import {money,modes} from '../services/planner'
import {local} from '../services/marketplace'
import CostLines from './CostLines'
import {duration} from '../services/journey'

export default function PlanComparison({plan,data,choose,partial=false}){
  const {t,language}=useAccount()
  const s=plan.summary
  return <article className="compare-card">
    <h2>{partial?t('Partial match','आंशिक मिलान'):plan.modes.map(m=>t(...modes[m])).join(' · ')}</h2>
    <p>{s.missing.length?t('Known subtotal','ज्ञात जम्मा'):t('Estimated cost','अनुमानित खर्च')}</p>
    <strong>{money(s.total)}</strong>
    {data.preferences.travellers>1&&<p>{money(Math.round(s.total/data.preferences.travellers))} {t('per traveller','प्रति यात्री')}</p>}
    <CostLines plan={plan} data={data}/>
    <p>{money(s.local)} {t('projected local spending','स्थानीय खर्च अनुमान')}</p>
    <p>{s.communities} / {data.preferences.selected.length} {t('stops with activities','गतिविधि भएका बिसौनी')}</p>
    <p>{plan.drive==null?t('Drive time unavailable','यात्रा समय उपलब्ध छैन'):duration(plan.drive,t)+' '+t('driving','सवारी')}</p>
    <details><summary>{t('Activities','गतिविधि')} · {plan.items.length}</summary>
      <ul>{plan.items.map((x,i)=><li key={i}><span>{local(x,language).title}</span><b>{money(x.cost)}</b></li>)}</ul>
    </details>
    {!partial&&<details><summary>{t('Why this plan?','यो योजना किन?')}</summary>
      <p>{s.providers} {t('potential local providers','सम्भावित स्थानीय प्रदायक')}</p>
      {plan.modes.map(k=><p key={k}>{k==='budget'?money(s.remaining)+' '+t('left in your budget','बजेटमा बाँकी'):k==='impact'?(s.local_percent??'—')+'% '+t('of known costs stay local','ज्ञात खर्च स्थानीय') :t('Experience categories','अनुभवको प्रकार')+' · '+new Set(plan.items.map(x=>x.category)).size}</p>)}
    </details>}
    <button className="primary" onClick={()=>choose(plan)}>{partial?t('Review incomplete draft','अपूर्ण मस्यौदा हेर्नुहोस्'):t('View plan','योजना हेर्नुहोस्')} →</button>
  </article>
}
