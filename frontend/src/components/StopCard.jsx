import {Link} from 'react-router'
import {useAccount} from '../services/auth'
import {local,dateTime} from '../services/marketplace'
import {duration,pointId} from '../services/journey'

export default function StopCard({item,focus,highlight,selected,update,max,scope}){
  const {language,t}=useAccount()
  const id=pointId(item),index=selected.indexOf(id)
  const community=local(item.community,language)
  const available=item.offers.filter(x=>x.available)
  return <article id={'stop-'+id} className={'stop-card '+(highlight===id?'highlight':'')}>
    <div className="flex justify-between items-start gap-2 flex-wrap">
      <h3><button type="button" aria-pressed={highlight===id} onClick={()=>focus(id)} lang={community.lang}>{index>=0&&(index+1)+'. '}{community.title}</button></h3>
      <strong className="extra">+{duration(item.individual,t)}</strong>
    </div>
    <p>{item.point['name_'+language]} · {item.point.access_notes}</p>
    <p>{t('Drive-only arrival','सवारी आगमन')} · {dateTime(item.arrival,language)}</p>
    {selected.length>0&&index<0&&selected.length<max&&<p>{t('Trip detour if added','थप्दा कुल अतिरिक्त समय')} · +{duration(item.combined,t)}</p>}
    <p className={available.length?'ready':'closed'}>{available.length?t(available.length+' available','उपलब्ध '+available.length):t('No matching availability','उपयुक्त समय छैन')}</p>
    <ul>{item.offers.map(o=><li key={o.public_id}><Link className="text-link" to={'/listing/'+o.public_id}>{local(o,language).title}</Link>
      {o.duration>0&&<> · {duration(o.duration*60,t)} {t('activity','गतिविधि')}</>}
      {!o.available&&<> · {t('Unavailable','अनुपलब्ध')}</>}
    </li>)}</ul>
    <div className="flex justify-between items-center flex-wrap gap-2 mt-2">
      <Link className="text-link" to={'/communities/'+item.community.public_id}>{t('Community details','समुदाय विवरण')}</Link>
      <button className={index>=0?'secondary':'primary'} disabled={index<0&&selected.length>=max}
        onClick={()=>update(index>=0?selected.filter(x=>x!==id):[...selected,id])}>
        {index>=0?t('Remove stop','हटाउनुहोस्'):t('Add stop','थप्नुहोस्')}</button>
    </div>
    {scope==='stop'&&index>=0&&<small>{t('Limit checked individually','प्रत्येक बिसौनीको सीमा जाँचियो')}</small>}
  </article>
}
