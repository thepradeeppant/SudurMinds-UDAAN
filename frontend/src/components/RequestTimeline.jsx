import {useAccount} from '../services/auth'
import {events} from '../services/bookings'
import {dateTime} from '../services/marketplace'
import RequestSummary from './RequestSummary'
import QuoteComparison from './QuoteComparison'

export default function RequestTimeline({part}){
  const {t,language}=useAccount()
  return <details>
    <summary>{t('Request history','अनुरोधको इतिहास')}</summary>
    <ol>{part.events.map((x,i)=><li key={i} className="rq-line">
      <small>{dateTime(x.created_at*1000,language)} · {x.role==='traveller'?t('Traveller','यात्री'):x.role==='system'?t('System','प्रणाली'):t('Coordinator','संयोजक')} · v{x.revision}</small>
      {t(...events[x.event])} {x.note}
    </li>)}</ol>
    {part.revisions.slice(0,-1).map(r=><details key={r.version}><summary>{t('Request','अनुरोध')} v{r.version}</summary><RequestSummary part={r}/></details>)}
    {part.quotes.map(q=><details key={q.id}><summary>{t('Quote','प्रस्ताव')} v{q.version} · {t(...events[q.result])}</summary>
      <QuoteComparison part={part.revisions[q.revision-1]} quote={q}/>
    </details>)}
  </details>
}
