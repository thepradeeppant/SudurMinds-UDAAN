import EarningsSummary from './EarningsSummary'
import {useAccount} from '../services/auth'
export default function VisitorTrends({data}){
 const {t}=useAccount()
 return <><h2>{t('Visitor trends','भ्रमण प्रवृत्ति')}</h2><EarningsSummary data={data.metrics} keys="visits guests groups individual organizers repeat" numbers/>
 <p>{t('One visit per fulfilled community order, by service date. Party sizes may include repeat visitors.','सेवा मितिअनुसार प्रति समुदाय अर्डर एक भ्रमण। समूहमा दोहोरिएका यात्री हुन सक्छन्।')}</p></>
}
