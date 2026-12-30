import {useAccount} from '../services/auth'
export default function SimulatedPayment(){
 const {t}=useAccount()
 return <div className="fin-demo"><strong>{t('Online payment rehearsal','अनलाइन भुक्तानी अभ्यास')}</strong>
 <p>{t('No wallet is connected. Use a fictional reference only.','वालेट जोडिएको छैन। नमुना सन्दर्भ मात्र प्रयोग गर्नुहोस्।')}</p>
 <label><input type="checkbox" required/> {t('Simulate a successful transfer','सफल भुक्तानीको नमुना')}</label></div>
}
