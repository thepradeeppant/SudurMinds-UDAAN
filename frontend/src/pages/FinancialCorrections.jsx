import {useAccount} from '../services/auth'
import SettlementBreakdown from '../components/SettlementBreakdown'
export default function FinancialCorrections({op}){
 const {t}=useAccount()
 return <><p>{t('Open a receipt to request a refund or reversal. Correct mistakes with a new entry after approval.','फिर्ता वा समायोजनका लागि रसिद खोल्नुहोस्। स्वीकृतिपछि नयाँ अभिलेख राख्नुहोस्।')}</p>
 <SettlementBreakdown op={op} role="coordinator"/></>
}
