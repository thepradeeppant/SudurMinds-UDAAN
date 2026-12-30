import {Link,Navigate,useNavigate} from 'react-router'
import {useAccount} from '../services/auth'
import PlanComparison from '../components/PlanComparison'
import PlanConflicts from '../components/PlanConflicts'

export default function CompareItineraries(){
  const {t,draft,setDraft}=useAccount()
  const navigate=useNavigate()
  if(!draft?.plans)return <Navigate to="/itinerary" replace/>
  function choose(plan){
    setDraft({...draft,plan,preferences:{...draft.preferences,mode:plan.modes?.[0]||draft.preferences.mode}})
    navigate('/itinerary/edit')
  }
  return <main className="frame market trip">
    <Link className="text-link" to="/itinerary">← {t('Change preferences','प्राथमिकता बदल्नुहोस्')}</Link>
    <h1>{draft.plans.length?t('Compare itineraries','योजना तुलना गर्नुहोस्'):t('No complete match found','पूरा मिलान भेटिएन')}</h1>
    {draft.demo&&<p className="demo-note">{t('Fictional demo · Nepal time','काल्पनिक नमुना · नेपाल समय')}</p>}
    <PlanConflicts issues={draft.reasons}/>
    {!draft.plans.length&&<p>{t('Which limit would you like to change?','कुन सीमा बदल्न चाहनुहुन्छ?')} <Link className="text-link" to="/itinerary">{t('Edit limits','सीमा बदल्नुहोस्')}</Link></p>}
    {draft.limited&&<p>{t('Showing a limited search. Other combinations may exist.','सीमित खोजी। अरू विकल्प हुन सक्छन्।')}</p>}
    <div className="compare-grid">
      {draft.plans.map(plan=><PlanComparison key={plan.modes[0]} {...{plan,choose}}/>)}
      {draft.partial&&<PlanComparison plan={draft.partial} choose={choose} partial/>}
    </div>
  </main>
}
