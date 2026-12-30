import {useAccount} from '../services/auth'
import PaymentVerification from './PaymentVerification'
import FinancialDelegation from '../components/FinancialDelegation'
import '../earnings.css'
export default function FinancialReview(){
 const {t}=useAccount()
 return <div className="rq wf fin"><h1>{t('Financial review','आर्थिक समीक्षा')}</h1><PaymentVerification/><FinancialDelegation/></div>
}
