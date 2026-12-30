import {useAccount} from '../services/auth'
import {money} from '../services/planner'
import {states} from '../services/allocations'
import {sum} from '../services/reservations'

export default function AllocationSummary({data:d}){
  const {t}=useAccount()
  const amount=d.plan?.subtotal??sum(d.held)
  const fees=d.terms.fees?.reduce((n,f)=>n+f.amount,0)||0
  const providers=new Set([...d.held,...(d.plan?.lines||[])].map(x=>x.provider)).size
  return <>
    <div className="row"><span>{d.reference} · {d.community}</span><strong className="rq-state">{t(...states[d.state])}</strong></div>
    <div className="al-totals" role="status">
      {[[t('Agreed total','सहमत जम्मा'),money(d.total)],[d.plan?t('Proposed shares','प्रस्तावित भाग'):t('Reserved shares','रोक्का भाग'),money(amount)],[t('Providers','प्रदायक'),providers]].map(([label,value])=><div key={label}><span>{label}</span><strong>{value}</strong></div>)}
    </div>
    {!!fees&&<p>{t('Separate quoted fees','छुट्टै शुल्क')} · {money(fees)}</p>}
    <p>{money(Math.round(d.total/d.terms.guests))} {t('per traveller','प्रति यात्री')}</p>
    <p>{t('Proposals use no stock. Holds protect availability temporarily. Provider amounts are estimates and no payment has been made.','प्रस्तावले मौज्दात रोक्दैन। रोक्का अस्थायी हो। रकम अनुमानित हो र भुक्तानी भएको छैन।')}</p>
  </>
}
