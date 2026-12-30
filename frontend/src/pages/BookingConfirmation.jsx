import {useAccount} from '../services/auth'
import {dateTime} from '../services/marketplace'
import {money} from '../services/planner'
import {tripPath,waiting} from '../services/workflows'
import CommunityRules from '../components/CommunityRules'
import FinalConsent from '../components/FinalConsent'
import Reconfirmation from '../components/Reconfirmation'
import CancellationForm from '../components/CancellationForm'

export default function BookingConfirmation({op,local}){
  const {t,language}=useAccount()
  const d=op.data
  return <>
    {d.total!=null&&<section className="wf-total">
      <div><small>{t('Agreed total','सहमत जम्मा')}</small><strong>{money(d.total)}</strong></div>
      <div><small>{d.guests} {t('travellers','यात्री')}</small><strong>{money(Math.round(d.total/d.guests))} {t('each','प्रति व्यक्ति')}</strong></div>
    </section>}
    {d.state==='expired'&&<p>{t('The confirmation window closed. A new quote is required.','पुष्टि गर्ने अवधि सकियो। नयाँ प्रस्ताव चाहिन्छ।')}</p>}
    {!['expired','cancelled','no_show'].includes(d.state)&&d.lines.map(x=><div className="wf-line" key={x.position}>
      <div className="row"><strong>{x.title}</strong><span>{x.covered} / {x.quantity} · {money(x.cost)}</span></div>
      <progress aria-label={x.title} max={x.quantity} value={x.covered}/>
      {x.covered<x.quantity&&<strong>{x.quantity-x.covered} {t('still needed','थप आवश्यक')}</strong>}
      {x.description&&<p>{x.description}</p>}
    </div>)}
    {!!d.place&&<p>{t('Pickup','सङ्कलन')} · {d.place}</p>}
    {d.terms?.fees?.map((f,i)=><p key={i}>{f.label} · {money(f.amount)}</p>)}
    {d.terms?.includes&&<p>{t('Includes','समावेश')} · {d.terms.includes}</p>}
    {d.terms?.excludes&&<p>{t('Excludes','समावेश छैन')} · {d.terms.excludes}</p>}
    {waiting.includes(d.state)&&<p className="rq-note">{t('Confirm by','पुष्टि गर्ने समय')} · {dateTime((d.consent_due||d.deadline)*1000,language)}</p>}
    {d.rules&&<CommunityRules rules={d.rules}/>}
    {local&&d.state==='verification'&&<form className="wf-card" onSubmit={e=>{e.preventDefault();op.act(tripPath(d.part_id,true)+'/verify',{checked:true})}}>
      <label><input required type="checkbox"/> {t('I verified all responses, quantities and current terms.','मैले सबै जवाफ, परिमाण र हालका सर्त जाँचें।')}</label>
      <button className="primary" disabled={op.busy}>{t('Verify coverage','आपूर्ति प्रमाणित गर्नुहोस्')}</button>
    </form>}
    {!local&&d.state==='consent'&&<>
      <FinalConsent op={op}/>
      <CancellationForm op={op} path={tripPath(d.part_id)+'/changes'} label={t('Request changes','संशोधन माग्नुहोस्')} hint={t('This releases the shares and asks for a new quote.','यसले बाँडफाँट फुकुवा गरी नयाँ प्रस्ताव माग्छ।')}/>
    </>}
    {d.state==='reconfirm'&&<Reconfirmation op={op} local={local}/>}
  </>
}
