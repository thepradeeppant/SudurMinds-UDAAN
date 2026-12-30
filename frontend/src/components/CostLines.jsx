import {useAccount} from '../services/auth'
import {money,fees} from '../services/planner'
import {local} from '../services/marketplace'

// Keep the server's priced lines, including fixed charges and weight rounding.
export default function CostLines({plan,data}){
  const {language,t}=useAccount()
  const {preferences,expenses,offers,stops}=data
  return <dl className="cost-lines">
    {preferences.selected.map((id,i)=>{
      const items=plan.items.filter(x=>x.stop===id)
      const name=stops?.[i]?local(stops[i],language).title:
        (items[0]||offers.find(o=>o.stop===id))?.community||t('Stop','बिसौनी')+' '+(i+1)
      return <div key={id}>
        <dt>{name}
          {!items.length&&<small>{t('No activity scheduled','गतिविधि राखिएको छैन')}</small>}
          {items.some(x=>x.beneficiary==='external')&&<small>{t('Includes outside services','बाह्य सेवा सहित')}</small>}
        </dt>
        <dd>{items.length?money(items.reduce((sum,x)=>sum+x.cost,0)):'—'}</dd>
      </div>
    })}
    {Object.entries(fees).filter(([k])=>Object.hasOwn(expenses,k)&&expenses[k]!==0).map(([k,label])=>
      <div key={k}><dt>{t(...label)}</dt><dd>{expenses[k]===null?t('Unknown','अज्ञात'):money(expenses[k])}</dd></div>)}
  </dl>
}
