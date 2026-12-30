import {useId} from 'react'
import {Link} from 'react-router'
import {useAccount} from '../services/auth'
export default function DestinationCard({p,choose}){
 const {language,t}=useAccount()
 const creditId=useId()
 const name=p['name_'+language]
 return <article>
 <p className="eyebrow">{p.district}</p>
 <h3>{name}</h3>
 {p.source_ref==='node/5160906935'&&<figure className="example-photo">
 <img loading="lazy" width="960" height="720" src="/dodhara.jpg" alt={name}/>
 <button type="button" className="photo-info" popoverTarget={creditId} aria-label={t('Photo source','तस्बिरको स्रोत')}>ⓘ</button>
 <figcaption id={creditId} popover="auto"><button className="credit-close" type="button" popoverTarget={creditId} popoverTargetAction="hide" aria-label={t('Close','बन्द गर्नुहोस्')}>×</button><a href="https://commons.wikimedia.org/wiki/File:Chadani_Dodhara_Suspension_Bridge.JPG">Shivagoutam</a> · <a href="https://creativecommons.org/licenses/by-sa/3.0/">CC BY-SA 3.0</a></figcaption>
 </figure>}
 <p><a href={'https://www.openstreetmap.org/'+p.source_ref}>{t('Mapped place','नक्साको स्थान')}</a> · {p.offset} m {t('from road point','सडक बिन्दुबाट')}</p>
 <div className="flex flex-wrap gap-3">
 {['origin','destination'].map((k,i)=>{
 const title=i?t('To','सम्म'):t('From','देखि')
 return <button key={k} className="text-link" aria-label={title+' '+name} onClick={()=>choose({[k]:p.public_id})}>{title} {i?'↙':'↗'}</button>
 })}
 </div>
 {p.community&&<Link className="text-link" to={'/communities/'+p.community}>{p['community_'+language]||t('Meet the hosts','आयोजक हेर्नुहोस्')} →</Link>}
 </article>
}
