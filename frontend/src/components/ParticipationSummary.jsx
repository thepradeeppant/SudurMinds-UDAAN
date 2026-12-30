import {useAccount} from '../services/auth'
import EarningsSummary from './EarningsSummary'
export default function ParticipationSummary({data}){
 const {t}=useAccount()
 return <><h2>{t('Who benefited','लाभान्वित समूह')}</h2>
 <EarningsSummary data={data.metrics} keys="participating earning households unknown nonstay mixed" numbers/>
 <p>{t('Each provider counts once. Households count only with a verified link and positive receipts. Mixed roles include stays and other work.','प्रदायक एक पटक गनिन्छ। प्रमाणित सम्बन्ध र प्राप्ति भएका घरपरिवार मात्र गनिन्छन्। मिश्रित काममा बास र अन्य सेवा पर्छन्।')}</p></>
}
