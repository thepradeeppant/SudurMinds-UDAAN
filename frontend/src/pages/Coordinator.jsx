import { useState } from 'react'
import { Link } from 'react-router'
import { Action, Codes, Field, Identifier, Password, Status } from '../components/Forms'
import { useAccount, useResource } from '../services/auth'
import { ProviderRecord } from './Provider'

function Invite({id,admin}){
  const {t}=useAccount()
  const [code,set]=useState('')
  if(code)return <Codes codes={[code]} close={()=>set('')}/>
  return <details><summary>{admin?t('Invite a nominated coordinator','मनोनीत संयोजकलाई निमन्त्रणा'):t('Invite a provider','प्रदायकलाई निमन्त्रणा')}</summary>
    <p>{t('Give the code privately to the intended person after checking their identity. It expires in seven days.','पहिचान जाँचेर सम्बन्धित व्यक्तिलाई मात्र कोड दिनुहोस्। कोड सात दिनमा समाप्त हुन्छ।')}</p>
    <Action path={admin?'/admin/coordinators':'/invitations'} label={t('Create invitation','निमन्त्रणा बनाउनुहोस्')}
        values={v=>({...v,community:id,role:admin?'coordinator':'provider'})} done={r=>set(r.code)}>
      <Identifier/>
      {admin&&<Field name="nomination_reference" label={t('Community nomination reference','समुदायको मनोनयन सन्दर्भ')}/>}
      <Password current/>
    </Action>
  </details>
}

function Manage({id,admin}){
  const {t,user}=useAccount()
  const roster=useResource('/memberships?community='+id)
  const records=useResource('/providers?community='+id)
  const actions={pending:['verify',t('Verify provider','प्रमाणित गर्नुहोस्')],verified:['suspend',t('Suspend provider','निलम्बन गर्नुहोस्')],suspended:['restore',t('Restore provider','पुनः सक्रिय गर्नुहोस्')]}
  const labels={verified:t('Verified','प्रमाणित'),pending:t('Pending','विचाराधीन'),suspended:t('Suspended','निलम्बित')}
  return <>
    <Invite id={id} admin={admin}/>
    <div className="flex gap-4 flex-wrap">
      {!admin&&<Link className="text-link" to={'/manage-community/'+id}>{t('Community profile','समुदाय परिचय')}</Link>}
      <Link className="text-link" to={'/reviews/'+id}>{t('Review queue','समीक्षा सूची')}</Link>
      <Link className="text-link" to={'/coordinator/rotation/'+id}>{t('Rotation and holds','पालो र रोक्का')}</Link>
      <Link className="text-link" to={'/coordinator/specifications/'+id}>{t('Offering specifications','सेवा मापदण्ड')}</Link>
      <Link className="text-link" to={'/meeting-points/'+id}>{t('Meeting points','भेट्ने स्थानहरू')}</Link>
    </div>
    {!admin&&<details><summary>{t('Add assisted provider','सहयोग लिने प्रदायक थप्नुहोस्')}</summary>
      <Action path="/providers" label={t('Create provider record','विवरण बनाउनुहोस्')} values={v=>({...v,community:id})} refresh>
        <Field name="display_name" label={t('Provider name','प्रदायकको नाम')}/>
        <Field name="consent_reference" label={t('Offline consent reference','लिखित सहमति सन्दर्भ')}/>
      </Action>
    </details>}
    <h2>{t('Providers','सेवा प्रदायक')}</h2>
    <Status data={records}/>
    {records?.providers?.map(item=>{
      const action=actions[item.verification_status]
      return <details key={item.public_id}>
        <summary>{item.display_name} · {labels[item.verification_status]}</summary>
        <p>{item.participation_mode==='assisted'?t('Assisted','सहयोगसहित'):t('Self-service','स्वयं सेवा')}</p>
        {!item.own&&action&&<Action path={'/providers/'+item.public_id+'/'+action[0]} label={action[1]} confirm={action[1]+'?'} refresh/>}
        {item.verification_status==='verified'&&<ProviderRecord item={item} admin={admin}/>}
      </details>
    })}
    <h2>{t('Memberships','सदस्यता')}</h2>
    <Status data={roster}/>
    {roster?.memberships?.filter(m=>m.account!==user.public_id && (admin || m.role==='provider')).map(m=>
      <details key={m.public_id}><summary>{m.display_name} · {m.role==='coordinator'?t('Coordinator','संयोजक'):t('Provider','प्रदायक')}</summary>
        <Action path={'/memberships/'+m.public_id+'/revoke'} label={t('Revoke membership','सदस्यता रद्द गर्नुहोस्')}
          confirm={t('End this membership permanently?','सदस्यता स्थायी रूपमा रद्द गर्ने?')} refresh>
          <Password current/>
        </Action>
      </details>)}
  </>
}

export function CommunityScope({admin=false}){
  const {user,language,t}=useAccount()
  const data=useResource(admin?'/communities':null)
  const [selected,set]=useState('')
  const list=admin?data?.communities:user.memberships.filter(m=>m.role==='coordinator'&&m.status==='active').map(m=>({...m,public_id:m.community}))
  if(!list)return <Status data={data}/>
  if(!list.length)return <p>{t('No active communities.','सक्रिय समुदाय छैन।')}</p>
  const id=list.find(c=>c.public_id===selected)?.public_id||list[0].public_id
  return <>
    <label>{t('Community','समुदाय')}<select value={id} onChange={e=>set(e.target.value)}>
      {list.map(c=><option key={c.public_id} value={c.public_id}>{c['name_'+language]}</option>)}
    </select></label>
    <Manage key={id} id={id} admin={admin}/>
  </>
}

export default function Coordinator(){
  const {t}=useAccount()
  return <><h1>{t('Coordination','समन्वय')}</h1><Link className="text-link" to="/coordinator/requests">{t('Review requests','अनुरोध जाँच्नुहोस्')} →</Link><Link className="text-link" to="/coordinator/operations">{t('Manage upcoming visits','आगामी भ्रमण व्यवस्थापन')} →</Link><CommunityScope/></>
}
