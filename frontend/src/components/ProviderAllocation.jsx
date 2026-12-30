import {useAccount} from '../services/auth'
import {money,time} from '../services/planner'
import {reasons,states} from '../services/allocations'
import {labels} from '../services/marketplace'
import ReservationStatus from './ReservationStatus'

export default function ProviderAllocation({line:x,item,op}){
  const {t}=useAccount()
  return <div className="al-provider">
    <div className="row"><strong>{x.name}</strong><strong>{money(x.subtotal)}</strong></div>
    <div className="row"><span>{x.quantity}{['kg','100g'].includes(item.unit)?' g':''} · {money(item.price)} / {t(...labels[item.unit])}</span>
      <small>{x.state?t(...states[x.state]):t(...reasons[x.reason])}</small></div>
    {x.state?<ReservationStatus hold={x} op={op}/>:<small>{time(x.start)} – {time(x.end)} · {x.available} {t('available','उपलब्ध')}</small>}
  </div>
}
