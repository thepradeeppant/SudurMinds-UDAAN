import TaskCard from '../components/TaskCard'
import {useAccount} from '../services/auth'
export default function MyWork(){
  const {t}=useAccount()
  return <TaskCard role="provider" path="/provider/tasks" title={t('My work','मेरो काम')}/>
}
