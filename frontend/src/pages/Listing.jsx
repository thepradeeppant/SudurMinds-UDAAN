import {Link,useParams} from 'react-router'
import {useAccount,useResource} from '../services/auth'
import {local,money,categories,dateTime} from '../services/marketplace'
import {Description,Picture} from '../components/ListingCard'
import {Status} from '../components/Forms'

export default function Listing(){
  const {id}=useParams()
  const {t,language}=useAccount()
  const item=useResource('/public/listings/'+id)
  if(!item||item.failed)return <main className="frame market"><Status data={item}/><Link to="/explore">{t('Explore','खोज्नुहोस्')}</Link></main>
  const copy=local(item,language)
  return <main className="frame market">
    <Link className="text-link" to={'/communities/'+item.community.public_id}>← {local(item.community,language).title}</Link>
    <div className="feature">
      <div>
        <p className="eyebrow">{t(...categories[item.category])} {item.demo&&t(' · Fictional demo',' · काल्पनिक नमुना')}</p>
        <h1 lang={copy.lang}>{copy.title}</h1>
        <strong>{money(item,t)} · {local(item.provider,language).title}</strong>
        <p>{t('Content language','विवरणको भाषा')} · {copy.lang==='en'?'English':'नेपाली'}</p>
        <Description item={item}/>
      </div>
      <aside className="panel">
        <Picture item={item}/>
        <h2>{item.available?t('Available','उपलब्ध'):item.quantity===0?t('Out of stock','मौज्दात छैन'):t('Unavailable','अनुपलब्ध')}</h2>
        {item.category==='product'?<>
          <p>{t('Stock','मौज्दात')} · {item.quantity} {item.measure==='g'?t('grams','ग्राम'):t('units','एकाइ')}</p>
          <p>{t('Community pickup','सामुदायिक सङ्कलन')} · {item.point} — {item.instructions}</p>
        </>:<>
          <p>{t('Group size','समूहको आकार')} · {item.minimum}–{item.capacity}</p>
          <p>{item.duration} {t('minutes','मिनेट')}</p>
          {item.rooms&&<p>{item.rooms} {t('rooms','कोठा')} · {item.beds} {t('beds','ओछ्यान')}</p>}
        </>}
        <p>{t('Advance notice (hours)','अग्रिम सूचना (घण्टा)')} · {item.notice}</p>
        <p>{t('Preparation (minutes)','तयारी (मिनेट)')} · {item.preparation}</p>
        <h2>{t('Upcoming times in Nepal','नेपालको समय')}</h2>
        {item.times.map((s,i)=><p key={i}>{dateTime(s.start,language)} – {dateTime(s.end,language)} {item.category!=='product'&&<>· {s.capacity} {t('places','स्थान')}</>}</p>)}
      </aside>
    </div>
  </main>
}
