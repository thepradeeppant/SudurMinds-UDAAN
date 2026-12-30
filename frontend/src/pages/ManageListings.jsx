import {useParams} from 'react-router'
import {useAccount,useResource} from '../services/auth'
import {money,states} from '../services/marketplace'
import ListingForm from '../components/ListingForm'
import AvailabilityForm from '../components/AvailabilityForm'
import {Publication} from '../components/ProfileForm'
import {Status} from '../components/Forms'

export default function ManageListings(){
  const {id}=useParams()
  const {t}=useAccount()
  const path='/providers/'+id+'/listings'
  const data=useResource(path)
  return <>
    <h1>{t('Manage listings','सूची व्यवस्थापन')}</h1>
    <Status data={data}/>
    {data?.rights?.listing&&<details><summary>{t('Create listing','सूची बनाउनुहोस्')}</summary><ListingForm path={path}/></details>}
    {data?.listings?.length===0&&<p>{t('No listings yet.','अहिलेसम्म सूची छैन।')}</p>}
    {data?.listings?.map(item=><details key={item.public_id}>
      <summary>{item.content.title} · {t(...states[item.state])}</summary>
      <p>{money(item,t)}</p>
      {data.rights.listing&&<Publication item={item}/>}
      {!data.rights.inventory&&<p>{t('An inventory grant is required to manage stock and time slots.','मौज्दात र समय व्यवस्थापन गर्न छुट्टै अनुमति आवश्यक छ।')}</p>}
      {data.rights.inventory&&item.state!=='suspended'&&<AvailabilityForm item={item}/>}
      {data.rights.listing&&!['pending','suspended'].includes(item.state)&&<details>
        <summary>{t('Edit listing','सूची सम्पादन')}</summary>
        <ListingForm item={item} path={'/listings/'+item.public_id}/>
      </details>}
    </details>)}
  </>
}
