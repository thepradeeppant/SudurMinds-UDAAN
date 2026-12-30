import {useAccount} from '../services/auth'
import {labels} from '../services/marketplace'
import {time,money} from '../services/planner'
import {alternatives,groups} from '../services/bookings'
import {scaled} from '../services/quotations'

export function Total({amount,guests,estimate=false}){
  const {t}=useAccount()
  return <div className="rq-total"><span>{estimate?t('Estimate','अनुमान'):t('Total','जम्मा')}</span>
    <strong>{amount==null?t('Needs a quote','प्रस्ताव चाहिन्छ'):money(amount)}</strong>
    {amount!=null&&guests>1&&<span>{money(amount/guests)} {t('per traveller','प्रति यात्री')}</span>}
  </div>
}
export function Line({item:x}){
  const {t}=useAccount()
  return <div className="rq-line">
    <div className="row"><strong>{x.title}</strong><strong>{x.cost==null?t('Unpriced','मूल्य बाँकी'):money(x.cost)}</strong></div>
    <div>{x.quantity}{scaled(x.unit)>1?' g':''} {x.price!=null?' × '+money(x.price):''} / {t(...labels[x.unit])}</div>
    <small>{x.date} · {time(x.start)} – {time(x.end)}</small>
    {x.place&&<p>{t('Collect at','सङ्कलन स्थल')} {x.place} · {x.pickup_instructions}</p>}
    {x.description&&<p>{t(...alternatives[x.substitution])} · {x.description}</p>}
    {x.rules&&<small>{x.rules}</small>}
    {x.includes&&<small>{t('Includes','समावेश')} · {x.includes}</small>}
    {x.excludes&&<small>{t('Excludes','बाहेक')} · {x.excludes}</small>}
  </div>
}
export function Pickup({terms:v}){
  const {t}=useAccount()
  return v.place&&<p>{t('Pickup','सङ्कलन')} · {v.place} · {time(v.pickup_start)} – {time(v.pickup_end)}</p>
}
export default function RequestSummary({part}){
  const {t}=useAccount()
  const v=part.terms
  return <>
    <p>{v.guests} {t('travellers · Nepal time','यात्री · नेपाल समय')} {v.group_name} {v.group_type&&t(...groups[v.group_type])}</p>
    {part.items.map((x,i)=><Line key={i} item={x}/>)}
    <Pickup terms={v}/>
    {v.phone&&<p>{t('Shared phone','साझा फोन')} · {v.phone}</p>}
    {v.diet&&<p>{t('Diet','खाना')} · {v.diet}</p>}
    {v.split_stay&&<p>{t('Multiple hosts permitted','धेरै घरमा बस्न अनुमति')}</p>}
    {v.access&&<p>{t('Access','पहुँच')} · {v.access}</p>}
    {v.instructions&&<p>{t('Instructions','निर्देशन')} · {v.instructions}</p>}
    <small>{v.alternatives.length?v.alternatives.map(k=>t(...alternatives[k])).join(' · '):t('No substitutions','विकल्प छैन')} · {v.partial?t('May propose fewer items','कम परिमाण प्रस्ताव गर्न सकिन्छ'):t('Full quantity only','पूरै परिमाण मात्र')}</small>
  </>
}
