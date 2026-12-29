import { useState } from 'react'
import { Link } from 'react-router'
import { Action, Field, Identifier, Password } from '../components/Forms'
import { useAccount } from '../services/auth'

export default function Recovery(){
  const {t,setUser}=useAccount()
  const [step,set]=useState('code')
  return <>
    <h1>{t('Recover account','खाता पुनः प्राप्ति')}</h1>
    {step==='done' ? <p role="status">{t('Password changed. Sign in again.','पासवर्ड परिवर्तन भयो। फेरि लग इन गर्नुहोस्।')}</p> : <>
      {step==='requested' && <p role="status">{t('If eligible, ask an administrator to verify your identity in person. A reset code expires in 15 minutes.','योग्य भए प्रशासकसँग प्रत्यक्ष पहिचान प्रमाणित गर्नुहोस्। कोड १५ मिनेटसम्म मान्य हुन्छ।')}</p>}
      {step==='assist' ? <>
        <p>{t('Request an in-person identity check. No message will be sent.','प्रत्यक्ष पहिचान जाँचको अनुरोध गर्नुहोस्। सन्देश पठाइने छैन।')}</p>
        <Action path="/auth/recovery/request" label={t('Request help','सहयोग माग्नुहोस्')} done={()=>set('requested')}><Identifier/></Action>
        <button className="text-link" onClick={()=>set('code')}>{t('Use a code','कोड प्रयोग गर्नुहोस्')}</button>
      </> : <>
        <Action path="/auth/recovery/confirm" label={t('Reset password','नयाँ पासवर्ड राख्नुहोस्')} done={()=>{setUser(null);set('done')}}>
          <Identifier/>
          <Field name="code" label={t('Recovery code','पुनः प्राप्ति कोड')} autoComplete="one-time-code"/>
          <Password/>
        </Action>
        <button className="text-link" onClick={()=>set('assist')}>{t('Lost your recovery codes?','कोड हरायो?')}</button>
      </>}
    </>}
    <p><Link className="text-link" to="/login">{t('Return to sign in','लग इनमा फर्कनुहोस्')}</Link></p>
  </>
}
