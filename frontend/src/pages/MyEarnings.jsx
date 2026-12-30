import {useTasks} from '../services/workflows'
import {useAccount} from '../services/auth'
import FinancialStatus from '../components/FinancialStatus'
import PaymentVerification from './PaymentVerification'
import SettlementBreakdown from '../components/SettlementBreakdown'
import EarningsSummary from '../components/EarningsSummary'
import {total} from '../services/finance'
export default function MyEarnings(){
 const {t}=useAccount()
 const op=useTasks('/earnings/me')
 const items=op.data?.items?.filter(x=>!x.blocked)||[]
 return <div className="wf rq fin"><h1>{t('My earnings','मेरो आम्दानी')}</h1>
 <FinancialStatus op={op}/>
 <EarningsSummary keys="completed received unsettled" data={{completed:total(items,'completed'),received:total(items,'received'),unsettled:total(items,'unsettled')}}/>
 <PaymentVerification refresh={op.reload}/>
 {op.data?.items&&<SettlementBreakdown role="provider" op={op}/>}
 </div>
}
