import TaskCard from '../components/TaskCard'
import {useAccount} from '../services/auth'
export default function MyTrips(){
  const {t}=useAccount()
  return <TaskCard role="traveller" path="/trips" title={t('My trips','मेरा यात्रा')}/>
}
