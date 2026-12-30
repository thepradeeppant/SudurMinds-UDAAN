import {useAccount} from '../services/auth'
import {label,ended} from '../services/workflows'
export default function WorkflowStatus({state}){
  const {t}=useAccount()
  return <span className={'wf-status '+(ended.includes(state)?'ended':state)}>{label(t,state)}</span>
}
