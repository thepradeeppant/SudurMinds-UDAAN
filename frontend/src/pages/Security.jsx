import { useState } from 'react'
import { Action, Codes, Password, Status } from '../components/Forms'
import { useAccount, useResource } from '../services/auth'

export default function Security(){
  const {t,user,setUser,language}=useAccount()
  const sessions=useResource('/auth/sessions')
  const [codes,set]=useState(null)
  if(codes) return <Codes codes={codes} close={()=>set(null)}/>
  return <>
    <h1>{t('Security','सुरक्षा')}</h1>
    <h2>{t('Signed-in sessions','सक्रिय सत्रहरू')}</h2>
    <Status data={sessions}/>
    {sessions?.sessions?.map(s=><div className="row" key={s.public_id}>
      <span>{new Date(s.created_at*1000).toLocaleString(language,{timeZone:'Asia/Kathmandu'})} · {t('Nepal time','नेपाली समय')}</span>
      {s.current?t('This session','हालको सत्र'):<Action path={'/auth/sessions/'+s.public_id} label={t('End session','सत्र बन्द गर्नुहोस्')} method="DELETE" refresh/>}
    </div>)}
    <h2>{t('Change password','पासवर्ड परिवर्तन')}</h2>
    <p>{t('This ends other sessions and replaces your recovery codes.','यसले अरू सत्र बन्द गर्छ र पुराना कोड बदल्छ।')}</p>
    <Action path="/auth/password" label={t('Change password','पासवर्ड बदल्नुहोस्')} done={r=>set(r.codes)} refresh>
      <Password current/><Password/>
    </Action>
    <details><summary>{t('Replace recovery codes','पुनः प्राप्ति कोड बदल्नुहोस्')}</summary>
      <Action path="/auth/recovery-codes" label={t('Replace codes','कोड बदल्नुहोस्')} done={r=>set(r.codes)}><Password current/></Action>
    </details>
    {!user.is_admin && <details><summary>{t('Close account','खाता बन्द गर्नुहोस्')}</summary>
      <p>{t('This ends all sessions and revokes your memberships.','सबै सत्र र सदस्यता समाप्त हुनेछन्।')}</p>
      <Action path="/account/closure" confirm={t('Permanently close this account?','खाता स्थायी रूपमा बन्द गर्ने?')} label={t('Close account','खाता बन्द गर्नुहोस्')} done={()=>setUser(null)}>
        <Password current/>
      </Action>
    </details>}
  </>
}
