import {Link,useParams} from 'react-router'
import {useAccount,useResource} from '../services/auth'
import {dateTime} from '../services/marketplace'
import {path,states} from '../services/allocations'
import {money} from '../services/planner'
import {Status} from '../components/Forms'
export default function AllocationHistory(){
  const {id}=useParams()
  const {t,language}=useAccount()
  const d=useResource(path(id))
  return <div className="rq allocation">
    <Link className="text-link" to={path(id)}>← {t('Collective allocation','सामूहिक बाँडफाँट')}</Link>
    <h1>{t('Allocation history','बाँडफाँट इतिहास')}</h1>
    <Status data={d}/>
    {d?.events?.map((x,i)=><div className="rq-line" key={i}>
      <small>{dateTime(x.created_at*1000,language)} · {x.actor||t('System','प्रणाली')} · v{x.version}</small>
      <strong>{t(...(states[x.event]||[x.event,x.event]))}</strong> {x.note}
      {d.proposals.filter(r=>r.version===x.version&&x.event==='proposal').map(r=><details key={r.version}>
        <summary>{t('Proposal','प्रस्ताव')} · {money(r.snapshot.subtotal)}</summary>
        {r.snapshot.lines.map((line,j)=><p key={j}>{line.name} · {line.quantity} · {money(line.subtotal)}</p>)}
      </details>)}
    </div>)}
  </div>
}
