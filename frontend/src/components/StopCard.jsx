import {Link} from 'react-router'
import {useAccount} from '../services/auth'
import {local,dateTime,money} from '../services/marketplace'
import {Picture} from './ListingCard'
import {duration,pointId} from '../services/journey'

export default function StopCard({number,item,focus,highlight,selected,update,max,scope}){
  const {language,t}=useAccount()
  const id=pointId(item),index=selected.indexOf(id)
  const community=local(item.community,language)
  const available=item.offers.filter(x=>x.available)
  const offers=[...item.offers].sort((a,b)=>Number(b.available)-Number(a.available)||
    (a.time||'').localeCompare(b.time||''))
  const time=new Intl.DateTimeFormat(language==='ne'?'ne-NP':'en-GB',{hour:'2-digit',minute:'2-digit',timeZone:'Asia/Kathmandu'})
  const showOffer=o=><li key={o.public_id}>
    <Link className="text-link" to={'/listing/'+o.public_id}>{local(o,language).title}</Link>
    {o.unit&&<span>{money(o,t)}</span>}
    <small>
      {o.available&&o.time&&(o.category==='product'?t('Pickup opens ','सङ्कलन सुरु '):'')+time.format(new Date(o.time))}
      {!o.available&&t('Unavailable','अनुपलब्ध')}
      {o.duration>0&&<> · {duration(o.duration*60,t)} {t('activity','गतिविधि')}</>}
    </small>
  </li>
  return <article id={'stop-'+id} className={'stop-card '+(highlight===id?'highlight':'')}>
    {(item.community.image||item.community.illustration)&&<Picture item={item.community}/>}
    <div className="flex justify-between items-start gap-2 flex-wrap">
      <h3><span className="place-number" aria-hidden="true">{number}</span><button type="button" aria-pressed={highlight===id} onClick={()=>focus(id)} lang={community.lang}>{index>=0&&<span className="sr-only">{index+1}. </span>}{community.title}</button></h3>
      <strong className="extra">+{duration(item.individual,t)}</strong>
    </div>
    {item.community.illustration&&<p className="stop-intro" lang={community.lang}>{community.description}</p>}
    <p>{item.point['name_'+language]}{item.point.access_notes!=='Fictional'&&<> · {item.point.access_notes}</>}</p>
    <p>{t('Drive-only arrival','सवारी आगमन')} · {dateTime(item.arrival,language)}</p>
    {selected.length>0&&index<0&&selected.length<max&&<p>{t('Trip detour if added','थप्दा कुल अतिरिक्त समय')} · +{duration(item.combined,t)}</p>}
    <p className={available.length?'ready':'closed'}>{available.length?t(available.length+' available','उपलब्ध '+available.length):t('No matching availability','उपयुक्त समय छैन')}</p>
    <ul className="stop-offers">{offers.slice(0,3).map(showOffer)}</ul>
    {offers.length>3&&<details className="more-offers">
      <summary>{t('More experiences','थप अनुभव')} ({offers.length-3})</summary>
      <ul className="stop-offers">{offers.slice(3).map(showOffer)}</ul>
    </details>}
    <div className="flex justify-between items-center flex-wrap gap-2 mt-2">
      <Link className="text-link" to={'/communities/'+item.community.public_id}>{t('Community details','समुदाय विवरण')}</Link>
      <button className={index>=0?'secondary':'primary'} disabled={index<0&&selected.length>=max}
        onClick={()=>update(index>=0?selected.filter(x=>x!==id):[...selected,id])}>
        {index>=0?t('Remove stop','हटाउनुहोस्'):t('Add stop','थप्नुहोस्')}</button>
    </div>
    {scope==='stop'&&index>=0&&<small>{t('Limit checked individually','प्रत्येक बिसौनीको सीमा जाँचियो')}</small>}
  </article>
}
