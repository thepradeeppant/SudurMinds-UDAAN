import PaymentForm from './PaymentForm'
import {available,maySettle} from '../services/settlements'
import {useAccount} from '../services/auth'
export default function SettlementForm({x,op}){
 const {t}=useAccount()
 if(x.unsettled<0)return <p role="alert">{t('Adjustment required','समायोजन आवश्यक')}</p>
 if(!maySettle(x))return x.unsettled>0&&!x.direct&&!x.assist?<p>{t('Financial delegation required','आर्थिक अधिकार आवश्यक')}</p>:null
 return <PaymentForm x={x} amount={available(x)} op={op} settlement/>
}
