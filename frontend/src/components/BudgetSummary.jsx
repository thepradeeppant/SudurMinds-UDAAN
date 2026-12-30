import {useAccount} from '../services/auth'
import {money,time} from '../services/planner'
import {duration} from '../services/journey'
import CostLines from './CostLines'
import ImpactPreview from './ImpactPreview'
export default function BudgetSummary({data}){
  const {t}=useAccount()
  const {plan,preferences:p}=data
  const s=plan.summary
  return <aside className="trip-aside">
    <section className="cost-box">
      <h2>{t('Cost breakdown','खर्च विवरण')}</h2>
      <p>{s.missing.length?t('Known subtotal','ज्ञात जम्मा'):t('Estimated cost','अनुमानित खर्च')}</p>
      <strong aria-live="polite">{money(s.total)}</strong>
      <p>{money(Math.round(s.total/p.travellers))} {t('per traveller','प्रति यात्री')}</p>
      <CostLines plan={plan} data={data}/>
      <dl><div><dt>{t('Group budget','समूहको बजेट')}</dt><dd>{money(s.budget)}</dd></div>
        <div><dt>{s.remaining<0?t('Over budget','बजेटभन्दा बढी'):s.missing.length?t('Before unknown costs','अज्ञात खर्च घटाउनुअघि'):t('Remaining','बाँकी')}</dt><dd>{money(Math.abs(s.remaining))}</dd></div>
      </dl>
      <p>{t('Tips and personal purchases are excluded unless added.','थप नगरिएको टिप र निजी किनमेल समावेश छैन।')}</p>
      <details><summary>{t('Driving & arrival','सवारी र आगमन')}</summary>
        <dl><div><dt>{t('Driving','सवारी')}</dt><dd>{plan.drive==null?'—':duration(plan.drive,t)}</dd></div>
          <div><dt>{t('Extra drive','थप सवारी')}</dt><dd>{plan.extra==null?'—':duration(plan.extra,t)}</dd></div>
          <div><dt>{t('Arrival · Nepal','आगमन · नेपाल')}</dt><dd>{plan.arrival==null?'—':time(plan.arrival)}</dd></div>
        </dl>
      </details>
    </section>
    <ImpactPreview summary={s}/>
  </aside>
}
