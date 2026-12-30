import {useParams} from 'react-router'
import {useTasks} from '../services/workflows'
import {useAccount} from '../services/auth'
import CommunityContribution from '../components/CommunityContribution'
import FinancialStatus from '../components/FinancialStatus'
import PaymentVerification from './PaymentVerification'
import SettlementBreakdown from '../components/SettlementBreakdown'
export default function TripPayments(){
 const {id}=useParams()
 const {t}=useAccount()
 const op=useTasks(id?'/trips/'+id+'/payments':'/payments')
 return <div className="wf rq fin"><h1>{t('Payments & contribution','भुक्तानी र योगदान')}</h1>
 <FinancialStatus op={op}/>
 {op.data?.items&&<><CommunityContribution data={op.data}/>
 <p>{t('Local spending includes verified payments for completed work, less refunds and reversals. Estimates stay separate.','सम्पन्न कामको प्रमाणित भुक्तानीबाट फिर्ता र उल्टाइएका रकम घटाइन्छ। अनुमान अलग छ।')}</p>
 <PaymentVerification refresh={op.reload}/>
 <SettlementBreakdown op={op} role="traveller"/></>}
 </div>
}
