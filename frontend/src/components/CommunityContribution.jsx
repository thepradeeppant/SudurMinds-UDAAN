import {useAccount} from '../services/auth'
import {money} from '../services/planner'
import {total} from '../services/finance'
export default function CommunityContribution({data}){
 const {t}=useAccount()
 const ready=data.items.filter(x=>!x.blocked)
 return <section className="wf-total">
 <div>{t('Agreed services','सहमत सेवा')}<strong>{money(data.confirmed??total(data.items,'confirmed'))}</strong></div>
 <div>{t('Your verified local spending','तपाईंको प्रमाणित स्थानीय खर्च')}<strong>{money(total(ready,'net'))}</strong></div>
 <div>{t('Outstanding','बाँकी')}<strong>{money(total(ready,'outstanding'))}</strong></div>
 {!!data.fees&&<p>{t('Fees excluded from local spending','स्थानीय खर्चमा नपर्ने शुल्क')} · {money(data.fees)}</p>}
 </section>
}
