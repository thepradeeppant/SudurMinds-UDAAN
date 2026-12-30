import {useResource,useAccount} from '../services/auth'
import {money} from '../services/planner'
export default function PublishedImpact({id}){
 const {t}=useAccount()
 const r=useResource('/public/communities/'+id+'/impact')
 return r?.contributors?<section className="impact-box"><h2>{t('Reviewed community summary','समीक्षित सामुदायिक सारांश')}</h2>
 {r.origin==='fictional'&&<strong>{t('Fictional demo','नमुना')}</strong>}
 <p>{r.from} – {r.to}</p>{money(r.revenue)} · {r.contributors} {t('providers','प्रदायक')}</section>:null
}
