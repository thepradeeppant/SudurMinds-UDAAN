import {useAccount} from '../services/auth'
import {assigned} from '../services/reservations'
import {money,time} from '../services/planner'
import ProviderAllocation from './ProviderAllocation'
import AllocationOverride from './AllocationOverride'
import AllocationReasons from './AllocationReasons'

export default function AllocationItems({data:d,op}){
  const {t}=useAccount()
  return d.items.map(x=>{
    const line=d.plan?.items.find(y=>y.position===x.position)
    const shares=[...d.held,...(d.plan?.lines||[])].filter(y=>y.position===x.position)
    const count=assigned(shares,x.position)
    const specs=d.specifications.filter(s=>s.unit===x.unit&&s.category===x.category)
    return <section className="rq-box" id={'item-'+x.position} tabIndex={-1} key={x.position}>
      <div className="row"><h2>{x.title}</h2><strong>{count} / {x.quantity}</strong></div>
      <progress aria-label={x.title} max={x.quantity} value={count}/>
      <p>{x.date} · {time(x.start)} – {time(x.end)} · {money(x.cost)}</p>
      {x.description&&<p>{x.description}</p>}
      {!shares.some(y=>y.state)&&<details open={!x.specification}>
        <summary>{t('Match specification','मापदण्ड मिलाउनुहोस्')} · {specs.find(s=>s.id===x.specification)?.name||t('Required','आवश्यक')}</summary>
        {specs.map(s=><form key={s.id} onSubmit={e=>{e.preventDefault();op.send('match',{position:x.position,specification:s.id,checked:true})}}>
          <strong>{s.name}</strong>
          <small>{Object.entries(s.attributes).filter(([k,v])=>k!=='pickup'&&v).map(([,v])=>v).join(' · ')}</small>
          <label><input type="checkbox" required/> {t('I checked the requested details, quality, access and location.','मैले माग, गुणस्तर, पहुँच र स्थान जाँचें।')}</label>
          <button disabled={op.busy} className="secondary">{t('Match','जोड्नुहोस्')} · {s.name}</button>
        </form>)}
        {!specs.length&&<p>{t('No compatible approved specification.','मिल्दो स्वीकृत मापदण्ड छैन।')}</p>}
      </details>}
      {shares.map(y=><ProviderAllocation key={y.id||y.listing} item={x} line={y} op={op}/>)}
      {line&&<AllocationReasons item={line}/>}
      {!!line?.choices.length&&<AllocationOverride line={line} op={op}/>}
    </section>
  })
}
