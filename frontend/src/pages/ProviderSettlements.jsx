import {useAccount} from '../services/auth'
import SettlementBreakdown from '../components/SettlementBreakdown'
export default function ProviderSettlements({op,settlements=false}){
 const {t}=useAccount()
 return <><h2>{t('All orders · current balances','सबै अर्डर · हालको बाँकी')}</h2>
 <SettlementBreakdown op={op} role="coordinator" settlements={settlements}/></>
}
