import {useAccount} from '../services/auth'
import EarningsSummary from './EarningsSummary'
export default function ReconciliationSummary({data}){
 const {t}=useAccount()
 return <section><h2>{t('Balances today','आजको हिसाब')}</h2>
 <EarningsSummary data={data.balances} keys="outstanding pending unsettled"/>
 {data.items.some(i=>i.unsettled<0)&&<p className="fin-demo">{t('Refund after distribution. Review the affected shares.','वितरणपछिको फिर्ता। सम्बन्धित हिस्सा जाँच्नुहोस्।')}</p>}
 <p>{t('All dates. Verified local collections less refunds, reversals and provider receipts give the unsettled balance.','सबै मिति। प्राप्त रकमबाट फिर्ता, उल्टाइएका र प्रदायकले पाएका रकम घटाउँदा बाँकी रकम देखिन्छ।')}</p></section>
}
