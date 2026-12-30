import {Link,useParams} from 'react-router'
import {useAccount} from '../services/auth'
import {useTasks} from '../services/workflows'
import {taskPath} from '../services/providerTasks'
import {Status} from '../components/Forms'
import WorkflowStatus from '../components/WorkflowStatus'
import ServiceCompletion from '../components/ServiceCompletion'
import WorkflowTimeline from '../components/WorkflowTimeline'
import ConnectionNotice from '../components/ConnectionNotice'

export default function AssignmentDetails(){
  const {id}=useParams()
  const {t}=useAccount()
  const op=useTasks(taskPath(id))
  const d=op.data
  return <div className="rq wf">
    <Link className="text-link" to="/provider/tasks">← {t('My work','मेरो काम')}</Link>
    <ConnectionNotice op={op}/><Status data={d}/>
    {d?.task&&<>
      <h1>{d.task.title}</h1>
      <div className="row"><span>{d.reference} · {d.community}</span><WorkflowStatus state={d.state}/></div>
      <h2>{t('Requirements · Nepal time','आवश्यकता · नेपाल समय')}</h2>
      {d.requirements.guests&&<p>{d.requirements.guests} {t('travellers','यात्री')} · {d.requirements.place} {d.requirements.diet}</p>}
      <ServiceCompletion op={op} item={d.task} role="provider"/>
      <WorkflowTimeline data={d}/>
    </>}
  </div>
}
