import {Link} from 'react-router'
import {useAccount,useResource} from '../services/auth'
import {local} from '../services/marketplace'
import {Picture} from '../components/ListingCard'
import {Status} from '../components/Forms'

export default function Communities(){
  const {language,t}=useAccount()
  const data=useResource('/public/communities')
  const records=data?.communities||[]
  const communities=data?.demo?[...records].sort((a,b)=>Number(Boolean(b.location))-Number(Boolean(a.location))):records
  return <main className="frame market">
    <p className="eyebrow">{data?.demo?t('Fictional demo','काल्पनिक नमुना'):t('Sudurpashchim','सुदूरपश्चिम')}</p>
    <h1>{t('Communities','समुदायहरू')}</h1>
    <Status data={data}/>
    {data?.communities?.length===0&&<p className="empty">{t('No communities have been published yet.','अहिलेसम्म समुदाय प्रकाशित भएका छैनन्।')}</p>}
    <div className="cards">{communities.map(item=>{
      const copy=local(item,language)
      return <article className="offer" key={item.public_id}><Picture item={item}/>
        <div className="offer-body" lang={copy.lang}>
          {item.location&&<p className="eyebrow">{item.location}</p>}
          <h2><Link to={'/communities/'+item.public_id}>{copy.title}</Link></h2>
          <p>{copy.description}</p>
        </div></article>
    })}</div>
  </main>
}
