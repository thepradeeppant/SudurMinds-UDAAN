import {useAccount} from '../services/auth'
import {inNepal} from '../services/providerTasks'

export default function AssistedResponse({item,stamp}){
  const {t}=useAccount()
  return <fieldset><legend>{t('Record an offline response','अफलाइन जवाफ लेख्नुहोस्')}</legend>
    <p>{t('Record the provider’s own decision. Leave out contact details and identity documents.','प्रदायककै निर्णय लेख्नुहोस्। सम्पर्क वा परिचयपत्र नराख्नुहोस्।')}</p>
    <label>{t('Response method','जवाफको माध्यम')}<select name="channel"><option value="person">{t('In person','प्रत्यक्ष')}</option><option value="phone">{t('Phone','फोन')}</option></select></label>
    <label>{t('Consent reference','सहमति सन्दर्भ')}<input required maxLength={80} name="reference"/></label>
    <label>{t('Response time in Nepal','जवाफ समय (नेपाल)')}<input type="datetime-local" name="responded" defaultValue={inNepal(stamp)} required min={inNepal(item.created_at)}/></label>
    <label>{t('Optional private note','वैकल्पिक निजी टिप्पणी')}<input name="note" maxLength={160}/></label>
    <label><input type="checkbox" required/> {t('I verified this response with the provider.','मैले प्रदायकसँग यो जवाफ प्रमाणित गरें।')}</label>
  </fieldset>
}
