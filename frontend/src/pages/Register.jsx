import { Link, useNavigate,useLocation } from 'react-router'
import { Action, Field, Identifier, Language, Password } from '../components/Forms'
import { useAccount } from '../services/auth'

export default function Register(){
  const {t,language,update}=useAccount()
  const navigate=useNavigate()
  const {state}=useLocation()
  return <>
    <h1>{t('Create account','खाता बनाउनुहोस्')}</h1>
    <Action path="/auth/register" label={t('Create account','खाता बनाउनुहोस्')} done={async ()=>{
      await update(true)
      navigate(state?.from||'/account',{replace:true})
    }}>
      <Field name="display_name" autoComplete="nickname" label={t('Display name','देखिने नाम')}/>
      <Identifier/>
      <Password/>
      <Language value={language}/>
      <small>{t('After signup, get recovery codes in Account → Security.','खाता बनाएपछि खाता → सुरक्षा बाट पुनः प्राप्ति कोड लिनुहोस्।')}</small>
    </Action>
    <Link state={state} className="text-link" to="/login">{t('Already registered? Sign in','खाता छ? लग इन गर्नुहोस्')}</Link>
  </>
}
