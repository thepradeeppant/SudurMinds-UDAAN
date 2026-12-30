import { Action, Field, Password, Status } from '../components/Forms'
import { Link } from 'react-router'
import ProfileForm from '../components/ProfileForm'
import ParticipationForm from '../components/ParticipationForm'
import { useAccount, useResource } from '../services/auth'

export function Assistance({path,grant}){
  const data=useResource(path+'/delegations')
  const {t}=useAccount()
  const labels={profile:t('Profile','प्रोफाइल'),household:t('Household','घरधुरी'),listing:t('Listings','सूची'),inventory:t('Inventory and availability','मौज्दात र उपलब्धता'),allocation:t('Collective participation','सामूहिक सहभागिता')}
  return <section>
    <h2>{t('Delegated access','प्रत्यायोजित अधिकार')}</h2>
    <Status data={data}/>
    {data?.delegations?.map(d=><div className="row" key={d.public_id}>
      {d.display_name} · {labels[d.permission]} · {new Date(d.expires_at*1000).toLocaleDateString('en-CA',{timeZone:'Asia/Kathmandu'})}
      <Action path={'/delegations/'+d.public_id} method="DELETE" label={t('Revoke','रद्द गर्नुहोस्')} refresh confirm={t('Revoke access now?','अहिले नै अधिकार रद्द गर्ने?')}/>
    </div>)}
    {grant && !!data?.coordinators?.length && <Action path={path+'/delegations'} label={t('Grant access','अधिकार दिनुहोस्')} values={v=>({...v,days:Number(v.days)})} refresh>
      <label>{t('Coordinator','संयोजक')}<select name="membership">{data.coordinators.map(m=><option key={m.public_id} value={m.public_id}>{m.display_name}</option>)}</select></label>
      <label>{t('Permission','अनुमति')}<select name="permission">{Object.entries(labels).map(([k,v])=><option key={k} value={k}>{v}</option>)}</select></label>
      <Field type="number" name="days" min={1} max={365} defaultValue={90} label={t('Duration in days','अवधि (दिन)')}/>
      <Field name="consent_reference" label={t('Consent reference','सहमति सन्दर्भ')}/>
      <Password current/>
    </Action>}
  </section>
}

function Household({path}){
  const {t}=useAccount()
  const data=useResource(path+'/household')
  if(!data||data.failed)return <Status data={data}/>
  const exists=!!data.public_id
  return <details><summary>{t('Household reference','घरधुरी सन्दर्भ')}</summary>
    <Action path={exists?'/households/'+data.public_id:'/households'} method={exists?'PATCH':'POST'} label={t('Save reference','सुरक्षित गर्नुहोस्')} refresh>
      <Field name="reference_label" label={t('Private label','निजी नाम')} defaultValue={data.reference_label}/>
      {!exists && <><input type="hidden" name="provider" value={path.split('/').pop()}/><Field name="consent_reference" label={t('Consent reference','सहमति सन्दर्भ')}/></>}
    </Action>
  </details>
}

export function ProviderRecord({item,own=false,admin=false}){
  const {t}=useAccount()
  const path='/providers/'+item.public_id
  return <>
    {(own||item.editable)&&<Action key={item.display_name} path={path} method="PATCH" label={t('Save name','नाम सुरक्षित गर्नुहोस्')} refresh>
      <Field name="display_name" label={t('Provider name','प्रदायकको नाम')} defaultValue={item.display_name}/>
    </Action>}
    {(own||item.household_access)&&<Household path={path}/>}
    {!own&&item.allocation_access&&<ParticipationForm id={item.public_id}/>}
    {(own||item.editable)&&<details><summary>{t('Public profile','सार्वजनिक परिचय')}</summary>
      <ProfileForm path={path+'/public-profile'}/></details>}
    {(own||item.listing_access||item.inventory_access)&&<div className="flex flex-wrap gap-4">
      <Link className="text-link" to={'/manage/'+item.public_id}>{t('Manage listings','सूची व्यवस्थापन')}</Link>
      {item.import_access&&!admin&&<Link className="text-link" to={'/import/'+item.public_id}>{t('CSV preview','CSV पूर्वावलोकन')}</Link>}
    </div>}
    <Assistance path={path} grant={own||(admin&&item.participation_mode==='assisted')}/>
  </>
}

export default function Provider(){
  const {user,t}=useAccount()
  return <>
    <h1>{t('Provider profile','प्रदायक प्रोफाइल')}</h1>
    <Link className="text-link" to="/provider/tasks">{t('Review assigned work','तोकिएको काम जाँच्नुहोस्')} →</Link>
    <Link className="text-link" to="/provider/participation">{t('My participation','मेरो सहभागिता')}</Link>
    {user.providers.filter(p=>p.verification_status==='verified').map(item=>
      <section key={item.public_id}><h2>{item.display_name}</h2><ProviderRecord item={item} own/></section>)}
  </>
}
