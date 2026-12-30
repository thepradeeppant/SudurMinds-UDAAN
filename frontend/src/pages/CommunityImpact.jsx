import ParticipationSummary from '../components/ParticipationSummary'
import VisitorTrends from '../components/VisitorTrends'
import ProductQuantities from '../components/ProductQuantities'
import {useAccount} from '../services/auth'
import ImpactSplit from '../components/ImpactSplit'
import RevenueChart from '../components/RevenueChart'
export default function CommunityImpact({data}){
 const {t}=useAccount()
 const {earning=0,nonstay=0,mixed=0}=data.metrics
 return <>
   {earning>0&&<section className="impact-roles">
     <h2>{t('Who earned beyond homestays?','घरबास बाहेक कसले आर्जन गर्‍यो?')}</h2>
     <ImpactSplit rows={[
       {label:t('Other services only','अन्य सेवा मात्रै'),value:nonstay},
       {label:t('Stays and other work','बास र अन्य काम'),value:mixed},
       {label:t('Stays only','बास मात्रै'),value:earning-nonstay-mixed}
     ]} center={earning} caption={t('providers paid','भुक्तानी पाएका प्रदायक')} format={String}/>
     <p>{t('Each provider with positive receipts in this period counts once.','यस अवधिमा खुद भुक्तानी पाउने हरेक प्रदायक एक पटक गनिन्छ।')}</p>
   </section>}
   <ParticipationSummary data={data}/>
   {Object.keys(data.categories).length>0&&<RevenueChart data={data.categories}/>}
   <VisitorTrends data={data}/><ProductQuantities data={data}/>
 </>
}
