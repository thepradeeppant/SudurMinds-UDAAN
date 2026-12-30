import {useParams} from 'react-router'
import {useAccount,useResource} from '../services/auth'
import {states,dateTime} from '../services/marketplace'
import {Action,Field,Status} from '../components/Forms'
import MeetingPointForm from '../components/MeetingPointForm'

function Point({p,edit}){
  const {t,language}=useAccount()
  const path='/meeting-points/'+p.public_id
  const {version,verification_status:state}=p
  const labels={...states,verified:['Verified','प्रमाणित']}
  const note=<Field label={t('Reason','कारण')} name="note" maxLength={300}/>
  return <details>
    <summary>{p['name_'+language]} · {t(...labels[state])}</summary>
    <p>{p.name_en} · {p.name_ne} · {p.point_type} · {p.latitude}, {p.longitude} ± {p.accuracy_metres} m</p>
    <p>{p.access_notes} · {p.car_access?t('Car','कार')+' ':''}{p.taxi_access?t('Taxi','ट्याक्सी'):''} {p.is_primary?t('· Primary','· मुख्य'):''}</p>
    <p>{t('Source and consent','स्रोत र सहमति')} · {p.source_reference} · {p.consent_reference}</p>
    <p>{t('Expires','म्याद')} · {dateTime(p.expires_at*1000,language)}</p>
    {p.note&&<p>{p.note}</p>}
    {edit&&state!=='pending'&&<details><summary>{t('Edit and resubmit','सम्पादन गरी पुनः पठाउनुहोस्')}</summary><MeetingPointForm path={path} point={p}/></details>}
    {edit&&state==='draft'&&p.can_submit===1&&<Action path={path+'/submit'} label={t('Submit for review','समीक्षाका लागि पठाउनुहोस्')} values={()=>({version})} refresh/>}
    {state==='pending'&&p.independent===1&&<>
      <Action path={path+'/review'} label={t('Verify point','प्रमाणित गर्नुहोस्')} values={v=>({version,decision:'verified',checked:v.checked==='on'})} refresh>
        <label><input type="checkbox" name="checked" required/> {t('I checked the public location, access, source and consent.','मैले सार्वजनिक स्थान, पहुँच, स्रोत र सहमति जाँचेँ।')}</label>
      </Action>
      <Action path={path+'/review'} label={t('Request changes','सुधार माग्नुहोस्')} values={v=>({...v,version,decision:'changes'})} refresh>{note}</Action>
    </>}
    {state!=='withdrawn'&&<details><summary>{t('Withdraw point','स्थान फिर्ता लिनुहोस्')}</summary>
      <Action path={path+'/withdraw'} label={t('Withdraw now','अहिले फिर्ता लिनुहोस्')} values={v=>({...v,version})} refresh>{note}</Action>
    </details>}
  </details>
}

export default function MeetingPoints(){
  const {id}=useParams()
  const {t}=useAccount()
  const path='/communities/'+id+'/meeting-points'
  const data=useResource(path)
  return <><h1>{t('Meeting points','भेट्ने स्थानहरू')}</h1>
    <p>{t('Use only authorized public locations. Never enter a household address or private contact.','अनुमति भएका सार्वजनिक स्थान मात्र राख्नुहोस्। घरको ठेगाना वा निजी सम्पर्क नराख्नुहोस्।')}</p>
    <Status data={data}/>
    {data?.edit&&<details><summary>{t('New meeting point','नयाँ भेट्ने स्थान')}</summary><MeetingPointForm path={path}/></details>}
    {data?.points?.map(p=><Point key={p.public_id} p={p} edit={data.edit}/>)}
  </>
}
