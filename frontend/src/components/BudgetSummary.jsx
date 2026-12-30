import {useAccount} from '../services/auth'
import {money,fees,time} from '../services/planner'
import {duration} from '../services/journey'
import ImpactPreview from './ImpactPreview'
export default function BudgetSummary({data}){
  const {t}=useAccount()
  const {plan,expenses,preferences:p}=data
  const s=plan.summary
  return <aside className="trip-aside">
    <section className="cost-box">
      <h2>{t('Trip summary','यात्रा सारांश')}</h2>
      <p>{s.missing.length?t('Known subtotal','ज्ञात जम्मा'):t('Estimated cost','अनुमानित खर्च')}</p>
      <strong aria-live="polite">{money(s.total)}</strong>
      <p>{money(Math.round(s.total/p.travellers))} {t('per traveller','प्रति यात्री')}</p>
      <dl><div><dt>{t('Budget','बजेट')}</dt><dd>{money(s.budget)}</dd></div>
        <div><dt>{t('Remaining','बाँकी')}</dt><dd>{money(s.remaining)}</dd></div>
        <div><dt>{t('Driving','सवारी')}</dt><dd>{plan.drive==null?'—':duration(plan.drive,t)}</dd></div>
        <div><dt>{t('Extra drive','थप सवारी')}</dt><dd>{plan.extra==null?'—':duration(plan.extra,t)}</dd></div>
        <div><dt>{t('Arrival · Nepal','आगमन · नेपाल')}</dt><dd>{plan.arrival==null?'—':time(plan.arrival)}</dd></div>
      </dl>
      <details><summary>{t('Additional expenses','थप खर्च')}</summary>
        <dl>{Object.entries(expenses).map(([k,v])=><div key={k}><dt>{t(...fees[k])}</dt><dd>{v===null?t('Unknown','अज्ञात'):money(v)}</dd></div>)}</dl>
        <p>{t('Traveller estimates. Tips and personal purchases are excluded unless added.','यात्रीको अनुमान। थप नगरिएको टिप र निजी किनमेल समावेश छैन।')}</p>
      </details>
      {s.missing.length>0&&<p>{t('Unknown','अज्ञात')} · {s.missing.map(k=>t(...fees[k])).join(', ')}</p>}
    </section>
    <ImpactPreview summary={s}/>
  </aside>
}
