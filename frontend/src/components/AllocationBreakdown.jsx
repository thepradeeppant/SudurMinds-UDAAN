import {useAccount} from '../services/auth'
import {states} from '../services/allocations'
import {money} from '../services/planner'
import {assigned} from '../services/reservations'

// Use the same proposal and active holds as the detail cards. A gap is never a share.
export default function AllocationBreakdown({data}){
  const {t}=useAccount()
  if(!data.plan&&!data.held.length)return null
  const shares=[...data.held,...(data.plan?.lines||[])]
  return <section className="al-breakdown" aria-labelledby="split-title">
    <h2 id="split-title">{t('How the order is shared','अर्डरको बाँडफाँट')}</h2>
    {data.items.map(item=>{
      const lines=shares.filter(line=>line.position===item.position)
      const count=assigned(lines,item.position)
      const unit=['kg','100g'].includes(item.unit)?t(' g',' ग्राम'):''
      return <div className="al-split" key={item.position}>
        <div className="row">
          <a className="text-link" href={'#item-'+item.position}>{item.title} ↓</a>
          <strong>{count} / {item.quantity}{unit}</strong>
        </div>
        <div className="al-track" aria-hidden="true">
          {lines.map(line=><span key={line.id||line.listing} style={{width:100*line.quantity/item.quantity+'%'}}/>)}
        </div>
        <ul>
          {lines.map(line=><li key={line.id||line.listing}>
            <span>{line.name} × {line.quantity}{unit}</span>
            <small>{t(...states[line.state||'proposed'])}</small>
            <b>{money(line.subtotal)}</b>
          </li>)}
        </ul>
        {count<item.quantity&&<strong className="al-gap">{t('Unassigned','बाँड्न बाँकी')} · {item.quantity-count}{unit}</strong>}
      </div>
    })}
  </section>
}
