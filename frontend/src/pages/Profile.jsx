import { Action, Field, Language } from '../components/Forms'
import { useAccount } from '../services/auth'

export default function Profile(){
  const {user,t,update}=useAccount()
  return <>
    <h1>{t('My profile','मेरो प्रोफाइल')}</h1>
    <p>{user.email||user.phone} · {t('Contact unverified','सम्पर्क अप्रमाणित')}</p>
    <small>{t('Account ID','खाता परिचय')} · {user.public_id}</small>
    <Action key={user.display_name+user.preferred_language} path="/account" method="PATCH" label={t('Save profile','सुरक्षित गर्नुहोस्')} done={()=>update(true)}>
      <Field label={t('Display name','देखिने नाम')} name="display_name" defaultValue={user.display_name}/>
      <Language value={user.preferred_language}/>
    </Action>
  </>
}
