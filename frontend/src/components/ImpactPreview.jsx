import {useAccount} from '../services/auth'
import {money,names} from '../services/planner'
import ImpactSplit from './ImpactSplit'
export default function ImpactPreview({summary:s}){
  const {t}=useAccount()
  return <section className="impact-box">
    <h2>{t('Community spending','सामुदायिक खर्च')}</h2>
    <strong>{money(s.local)}</strong>
    <p>{t('Projected local spending','अनुमानित स्थानीय खर्च')}</p>
    <ImpactSplit rows={['local','external','unknown'].map(k=>({label:t(...names[k]),value:s[k]}))}
      center={s.local_percent==null?'—':s.local_percent.toFixed(2)+'%'} caption={t('local share','स्थानीय हिस्सा')} format={money}/>
    <dl>
      <div><dt>{t('Potential local providers','सम्भावित स्थानीय प्रदायक')}</dt><dd>{s.providers}</dd></div>
      <div><dt>{t('Communities included','समुदाय')}</dt><dd>{s.communities}</dd></div>
      <div><dt>{t('Unassigned services','तोक्न बाँकी सेवा')}</dt><dd>{s.unassigned}</dd></div></dl>
    <details><summary>{t('How is this calculated?','गणना कसरी हुन्छ?')}</summary>
      <p>{t('Local listing charges divided by known spending. Each local provider counts once. Outside operators, taxes and unclassified expenses are excluded from the local amount.','ज्ञात खर्चमा स्थानीय सेवाको अंश। प्रत्येक स्थानीय प्रदायक एक पटक मात्र गनिन्छ। बाह्य शुल्क, कर र वर्गीकरण बाँकी खर्च स्थानीय रकममा पर्दैन।')}</p></details>
    <p>{t('These are planning estimates. No services have been reserved and no provider income has been confirmed.','यी अनुमान हुन्। सेवा आरक्षित वा प्रदायकको आय पुष्टि भएको छैन।')}</p>
  </section>
}
