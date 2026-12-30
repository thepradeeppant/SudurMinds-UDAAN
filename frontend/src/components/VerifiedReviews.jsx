import {useAccount,useResource} from '../services/auth'
import {tags} from '../services/feedback'
export default function VerifiedReviews({id}){
  const {t}=useAccount()
  const d=useResource('/public/communities/'+id+'/feedback')
  if(!d?.count)return null
  return <section className="wf"><h2>{t('Verified feedback','प्रमाणित प्रतिक्रिया')} · {d.count} {d.average&&' · '+d.average+' / 5'}</h2>
    {d.items.map((x,i)=><article className="wf-card" key={i}><strong>{t('Verified visitor','प्रमाणित आगन्तुक')} · {x.score} / 5</strong>
      <p>{x.comment}</p><small>{x.tags.map(k=>t(...tags[k])).join(' · ')}</small>
    </article>)}
  </section>
}
