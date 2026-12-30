import TaskCard from '../components/TaskCard'
import {useAccount} from '../services/auth'
export default function CommunityOperations(){
  const {t}=useAccount()
  return <TaskCard role="coordinator" path="/coordinator/operations" title={t('Community operations','समुदाय व्यवस्थापन')}/>
}
