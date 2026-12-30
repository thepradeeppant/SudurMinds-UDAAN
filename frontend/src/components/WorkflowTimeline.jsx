import {useAccount} from '../services/auth'
import {label} from '../services/workflows'
import {dateTime} from '../services/marketplace'
export default function WorkflowTimeline({data}){
  const {t,language}=useAccount()
  return <details><summary>{t('Activity history','गतिविधि इतिहास')}</summary>
    <ol className="wf-history">{data.events.map(e=><li key={e.version}>
      <strong>{label(t,e.event)}</strong> · {dateTime(e.at*1000,language)}
      {e.actor&&<p>{e.actor} {e.note&&' · '+e.note}</p>}
    </li>)}</ol>
  </details>
}
