import {Link,useSearchParams} from 'react-router'
import {useAccount,useResource} from '../services/auth'
import {paisa} from '../services/marketplace'
import {Status} from '../components/Forms'
import ListingCard from '../components/ListingCard'
import SearchFilters from '../components/SearchFilters'

export function Results({data}){
  const {t}=useAccount()
  if(!data||data.failed)return <Status data={data}/>
  if(!data.total)return <p className="empty" role="status">{t('No matching offerings. Try another date or fewer filters.','मिल्ने सेवा भेटिएन। अर्को मिति वा कम फिल्टर छान्नुहोस्।')}</p>
  return <div className="cards">{data.listings.map(x=><ListingCard key={x.public_id} item={x}/>)}</div>
}
export default function Explore(){
  const {t}=useAccount()
  const [params,set]=useSearchParams()
  const query=new URLSearchParams(params)
  for(const key of ['min','max'])if(query.has(key))query.set(key,paisa(query.get(key)))
  const data=useResource('/public/listings?'+query)
  const places=useResource('/public/communities')
  const page=Number(params.get('page')||1)
  const go=n=>set({...Object.fromEntries(params),page:n})
  return <main className="frame market">
    <p className="eyebrow">{t('Sudurpashchim','सुदूरपश्चिम')} {data?.demo&&t(' · Fictional demo · Illustrative images',' · काल्पनिक नमुना · उदाहरण तस्बिर')}</p>
    <div className="market-heading">
      <h1>{t('Explore local offerings','स्थानीय सेवा र उत्पादन')}</h1>
      {data?.demo&&<Link className="text-link" to="/plan">{t('Find stops along your route','मार्गका बिसौनी खोज्नुहोस्')} →</Link>}
    </div>
    <SearchFilters key={params.toString()+Boolean(places?.communities)} params={params} apply={set} communities={places?.communities||[]}/>
    {places?.failed&&<Status data={places}/>}
    <div className="flex justify-between items-center">
      <strong aria-live="polite">{data?.total!=null&&t(data.total+' results',data.total+' नतिजा')}</strong>
      <button className="text-link" onClick={()=>set({})}>{t('Clear filters','फिल्टर हटाउनुहोस्')}</button>
    </div>
    <Results data={data}/>
    <div className="flex gap-4 mt-5">
      {page>1&&<button className="secondary" onClick={()=>go(page-1)}>{t('Previous','अघिल्लो')}</button>}
      {page*12<data?.total&&<button className="secondary" onClick={()=>go(page+1)}>{t('Next','अर्को')}</button>}
    </div>
  </main>
}
