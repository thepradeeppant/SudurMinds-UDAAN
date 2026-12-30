import {useAccount} from '../services/auth'
import {total,groupByPart} from '../services/finance'
import EarningsSummary from './EarningsSummary'
import SettlementForm from './SettlementForm'
import PaymentForm from './PaymentForm'
import PaymentHistory from './PaymentHistory'
import CorrectionForm from './CorrectionForm'
export default function SettlementBreakdown({op,role,settlements=false}){
 const {t}=useAccount()
 const local=role==='coordinator'
 const visitor=role==='traveller'
 return groupByPart(op.data.items).map(group=>{
  const x=group[0]
  const eligible=group.filter(y=>!y.blocked)
  const amount=total(eligible,'outstanding')-total(eligible,'pending')
  return <section className="wf-card" key={x.part}>
   <h2>{x.reference}</h2>
   {local&&x.collect&&x.kind==='group'&&amount>0&&!settlements&&<PaymentForm x={x} op={op} amount={amount}/>}
   {group.map(y=><div className="fin-share" key={y.id}>
     <h3>{y.title} · {y.quantity} {['kg','100g'].includes(y.unit)?'g':''} {!visitor&&' · '+y.name}</h3>
     {!!y.short&&<p>{t('Short delivery · check agreed and actual quantities','अपुग आपूर्ति · परिमाण जाँच्नुहोस्')}</p>}
     <EarningsSummary data={y} keys={visitor?'completed net outstanding':'confirmed completed received outstanding unsettled'}/>
     {!visitor&&y.kind!=='group'&&y.assist&&!y.blocked&&y.outstanding>y.pending&&<PaymentForm x={y} op={op} amount={y.outstanding-y.pending}/>}
     {local&&y.collect&&(y.direct||y.assist)&&<SettlementForm x={y} op={op}/>}
     <PaymentHistory op={op} x={y} local={local}/>
     <CorrectionForm x={y} op={op}/>
   </div>)}
  </section>
 })
}
