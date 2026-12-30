import {Link,useParams} from 'react-router'
import VerifiedReviews from '../components/VerifiedReviews'
import PublishedImpact from '../components/PublishedImpact'
import {useAccount,useResource} from '../services/auth'
import {local} from '../services/marketplace'
import {Description,Picture} from '../components/ListingCard'
import {Status} from '../components/Forms'
import {Results} from './Explore'

export default function Community(){
  const {id}=useParams()
  const {language,t}=useAccount()
  const item=useResource('/public/communities/'+id)
  const results=useResource('/public/listings?community='+id)
  if(!item||item.failed)return <main className="frame market"><Status data={item}/></main>
  const copy=local(item,language)
  return <main className="frame market">
    <Link className="text-link" to="/communities">← {t('Communities','समुदायहरू')}</Link>
    <div className="community-intro">
      <Picture item={item}/>
      {item.demo&&<p className="eyebrow">{t('Fictional hosts and offers','काल्पनिक आयोजक र सेवा')}</p>}
      <h1 lang={copy.lang}>{copy.title}</h1>
      <Description item={item}/>
      <Link className="secondary" to={'/requests/new?community='+id}>{t('Group request','समूह अनुरोध')}</Link>
    </div>
    {item.guide?.length>0&&<section className="local-notes">
      <h2>{t('Around the district','जिल्लाको चिनारी')}</h2>
      <p>{t('Regional background only. These places and activities are separate from the offers below.','जिल्लाबारे जानकारी मात्र। तलका सेवामा यहाँका सबै भ्रमण र गतिविधि समेटिएका छैनन्।')}</p>
      <div>{item.guide.map(note=><article key={note.url}>
        <h3>{t(note.title,note.title_ne)}</h3>
        <p>{note[language]}</p>
        <a className="text-link" href={note.url} target="_blank" rel="noreferrer">{note.credit} ↗</a>
      </article>)}</div>
    </section>}
    {item.providers.map(p=><details key={p.public_id}><summary>{local(p,language).title} ＋</summary><Description item={p}/></details>)}
    <h2>{t('Local offerings','स्थानीय सेवा')}</h2>
    <Results data={results}/>
    <VerifiedReviews id={id}/>
    <PublishedImpact id={id}/>
    <Link className="text-link" to={'/explore?community='+id}>{t('Explore all','सबै हेर्नुहोस्')} →</Link>
    <Link className="secondary ml-2" to="/plan">{t('Plan a route','मार्ग योजना')}</Link>
  </main>
}
