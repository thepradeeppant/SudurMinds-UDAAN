import { useState } from 'react'
import {Link} from 'react-router'
import { Action, Codes, Field, Password, Status } from '../components/Forms'
import { useAccount, useResource } from '../services/auth'
import { CommunityScope } from './Coordinator'

export default function Administration(){
  const {t,update}=useAccount()
  const data=useResource('/admin/users')
  const [code,set]=useState('')
  if(code)return <Codes codes={[code]} close={()=>{set('');void update()}}/>
  return <>
    <h1>{t('Administration','प्रशासन')}</h1>
    <Link className="text-link" to="/moderation/feedback">{t('Review feedback and deliveries','प्रतिक्रिया र सन्देश जाँच्नुहोस्')}</Link>
    <details><summary>{t('Create community','समुदाय बनाउनुहोस्')}</summary>
      <Action path="/admin/communities" label={t('Create community','समुदाय बनाउनुहोस्')} refresh>
        <Field name="name_en" label={t('English name','अङ्ग्रेजी नाम')}/>
        <Field name="name_ne" label={t('Nepali name','नेपाली नाम')}/>
        <Field name="district" label={t('District','जिल्ला')}/>
      </Action>
    </details>
    <CommunityScope admin/>
    <h2>{t('Recovery requests','खाता फिर्ता अनुरोध')}</h2>
    <Status data={data}/>
    {data?.requests?.length===0 && <p>{t('No pending requests.','नयाँ अनुरोध छैन।')}</p>}
    {data?.requests?.map(r=><details key={r.public_id}>
      <summary>{r.display_name} · {r.account}</summary>
      <p>{t('Verify the account ID against independent, previously recorded evidence. If uncertain, stop. Hand the code to the verified person privately.','पहिल्यै प्रमाणित अभिलेखसँग खाता जाँच्नुहोस्। शङ्का भए रोक्नुहोस्। सम्बन्धित व्यक्तिलाई मात्र कोड दिनुहोस्।')}</p>
      <Action path={'/admin/recovery/'+r.public_id+'/authorize'} label={t('Issue reset code','कोड दिनुहोस्')} done={r=>set(r.code)}>
        <Field name="evidence_reference" label={t('Verification reference','प्रमाणीकरण सन्दर्भ')}/>
        <Password current/>
      </Action>
    </details>)}
    <h2>{t('Platform accounts','प्रयोगकर्ता खाता')}</h2>
    {data?.users?.filter(u=>!u.is_admin).map(u=>{
      const suspend=u.account_status==='active'
      const label=suspend?t('Suspend account','खाता निलम्बन गर्नुहोस्'):t('Restore account','खाता पुनः सक्रिय गर्नुहोस्')
      return <details key={u.public_id}>
        <summary>{u.display_name} · {suspend?t('Active','सक्रिय'):t('Suspended','निलम्बित')}</summary>
        <p>{u.public_id}</p>
        <Action path={'/admin/users/'+u.public_id+(suspend?'/suspend':'/restore')} confirm={label+'?'} label={label} refresh>
          <Password current/>
        </Action>
      </details>
    })}
  </>
}
