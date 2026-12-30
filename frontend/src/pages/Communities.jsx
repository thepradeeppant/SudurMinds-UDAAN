import {Link,useSearchParams} from 'react-router'
import {useAccount,useResource} from '../services/auth'
import {local} from '../services/marketplace'
import {Picture} from '../components/ListingCard'
import {Status} from '../components/Forms'
import {districts} from '../services/districts'

const normalize=s=>s.normalize('NFC').toLowerCase().replace(/[\s·-]+/gu,'')

export default function Communities(){
  const {language,t}=useAccount()
  const [params,setParams]=useSearchParams()
  const search=params.get('q')||''
  const district=params.get('district')||''
  function change(key,value){
    const next=new URLSearchParams(params)
    if(value)next.set(key,value)
    else next.delete(key)
    setParams(next,{replace:true})
  }
  const data=useResource('/public/communities')
  const records=data?.communities||[]
  const communities=data?.demo?[...records].sort((a,b)=>Number(Boolean(b.location))-Number(Boolean(a.location))):records
  const areas=[...new Set(records.map(r=>r.location).filter(Boolean))].sort()
  const filtered=communities.filter(r=>(!district||r.location===district)&&
    (!search||[r.title,r.alt_title,r.location,districts[r.location],r.description,r.alt_description,
      ...(r.specialties||[]).flat(),...(r.topics||[]).flat()].some(text=>text&&normalize(text).includes(normalize(search)))))
  return <main className="frame market">
    <p className="eyebrow">{t('Sudurpashchim','सुदूरपश्चिम')}</p>
    <h1>{t('Communities','समुदायहरू')}</h1>
    {data?.demo&&<p>{t('Explore the region with fictional host groups, activities and prices.','यहाँका आयोजक समूह, गतिविधि र मूल्य अभ्यासका लागि काल्पनिक हुन्।')}</p>}
    <Status data={data}/>
    {records.length>0&&<section className="filters community-filters" role="search" aria-label={t('Find communities','समुदाय खोज्नुहोस्')}>
      <label>{t('Place, food or craft','ठाउँ, परिकार वा हस्तकला')}
        <input type="search" value={search} placeholder={t('Try Darchula, dhikri or weaving','दार्चुला, ढिक्री वा बुनाइ')} onChange={e=>change('q',e.target.value)}/>
      </label>
      {!!areas.length&&<label>{t('District','जिल्ला')}
        <select value={district} onChange={e=>change('district',e.target.value)}>
          <option value="">{t('All districts','सबै जिल्ला')}</option>
          {areas.map(d=><option value={d} key={d}>{t(d,districts[d]||d)}</option>)}
        </select>
      </label>}
      <button className="text-link" onClick={()=>setParams({},{replace:true})}>{t('Clear filters','छनोट हटाउनुहोस्')}</button>
    </section>}
    {!!records.length&&<p role="status">{filtered.length?t(filtered.length+' results',filtered.length+' नतिजा'):t('No matches. Try another place or clear the filters.','मिल्ने समुदाय भेटिएन। अर्को ठाउँ खोज्नुहोस् वा छनोट हटाउनुहोस्।')}</p>}
    {data?.communities?.length===0&&<p className="empty">{t('No communities have been published yet.','अहिलेसम्म समुदाय प्रकाशित भएका छैनन्।')}</p>}
    <div className="cards">{filtered.map(item=>{
      const copy=local(item,language)
      return <article className="offer" key={item.public_id}><Picture item={item}/>
        <div className="offer-body" lang={copy.lang}>
          {item.location&&<p className="eyebrow">{t(item.location,districts[item.location]||item.location)}</p>}
          <h2><Link to={'/communities/'+item.public_id}>{copy.title}</Link></h2>
          <p>{copy.description}</p>
          {item.specialties&&<ul className="host-specialties">{item.specialties.map(pair=><li key={pair[0]}>{t(...pair)}</li>)}</ul>}
        </div></article>
    })}</div>
  </main>
}
