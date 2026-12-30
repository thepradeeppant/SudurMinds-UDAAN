import {useAccount} from '../services/auth'
import {money,modes} from '../services/planner'
import {local} from '../services/marketplace'
import {duration} from '../services/journey'

export default function PlanComparison({plan,choose,partial=false}){
  const {t,language}=useAccount()
  const s=plan.summary
  return <article className="compare-card">
    <h2>{partial?t('Partial match','आंशिक मिलान'):plan.modes.map(m=>t(...modes[m])).join(' · ')}</h2>
    <strong>{money(s.total)}</strong>
    <p>{money(s.local)} {t('projected local spending','स्थानीय खर्च अनुमान')}</p>
    <p>{s.providers} {t('potential local providers','सम्भावित स्थानीय प्रदायक')}</p>
    <p>{plan.extra===null?t('Drive time unavailable','यात्रा समय उपलब्ध छैन'):'+'+duration(plan.extra,t)+' '+t('driving','सवारी')}</p>
    <ul>{plan.items.map((x,i)=><li key={i}>{local(x,language).title}</li>)}</ul>
    {!partial&&<details open><summary>{t('Why this plan?','यो योजना किन?')}</summary>
      {plan.modes.map(k=><p key={k}>{k==='budget'?money(s.remaining)+' '+t('left in your budget','बजेटमा बाँकी'):k==='impact'?(s.local_percent??'—')+'% '+t('of known costs stay local','ज्ञात खर्च स्थानीय') :t('Experience categories','अनुभवको प्रकार')+' · '+new Set(plan.items.map(x=>x.category)).size}</p>)}
    </details>}
    <button className="primary" onClick={()=>choose(plan)}>{partial?t('Review incomplete draft','अपूर्ण मस्यौदा हेर्नुहोस्'):t('View plan','योजना हेर्नुहोस्')} →</button>
  </article>
}
