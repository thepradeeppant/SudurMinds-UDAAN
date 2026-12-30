import {Link} from 'react-router'
import {useAccount,useResource} from '../services/auth'
import {Status} from '../components/Forms'
import {dateTime} from '../services/marketplace'
import {events,useOperation} from '../services/bookings'
import {label} from '../services/workflows'
import {noticePath,readNotices} from '../services/notifications'

export default function Notifications(){
  const {t,language,update}=useAccount()
  const data=useResource('/notifications')
  const {run,error,busy}=useOperation()
  const read=id=>run(async()=>{await readNotices(id);await update()})
  return <div className="rq">
    <div className="row"><h1>{t('Notifications','सूचना')}</h1>
      {!!data?.unread&&<button className="secondary" disabled={busy} onClick={()=>read()}>{t('Mark all read','सबै पढियो')}</button>}</div>
    <Status data={data}/>
    {error&&<p role="alert">{error}</p>}
    {data?.notifications?.length===0&&<p>{t('No updates yet.','अहिले कुनै सूचना छैन।')}</p>}
    {data?.notifications?.map(n=><article key={n.id} className="rq-line">
      <small>{dateTime(n.created_at*1000,language)} · {n.community}</small>
      <div className="row"><Link className="text-link" to={noticePath(n)}>{n.reference} · {n.workflow?label(t,n.event):t(...events[n.event])}</Link>
        {!n.read_at&&<button className="secondary" disabled={busy} onClick={()=>read(n.id)}>{t('Mark read','पढियो')}</button>}</div>
    </article>)}
  </div>
}
