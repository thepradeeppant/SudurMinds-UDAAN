import {useAccount} from '../services/auth'
import ParticipationForm from '../components/ParticipationForm'

export default function CollectiveParticipation(){
  const {user,t}=useAccount()
  return <div className="rq"><h1>{t('My participation','मेरो सहभागिता')}</h1>
    {user.providers.filter(p=>p.verification_status==='verified').map(p=><section key={p.public_id}>
      <h2>{p.display_name}</h2><ParticipationForm id={p.public_id}/>
    </section>)}
  </div>
}
