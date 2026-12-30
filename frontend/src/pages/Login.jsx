import { Link, useLocation, useNavigate } from 'react-router'
import { Action, Field, Identifier } from '../components/Forms'
import { useAccount } from '../services/auth'

export default function Login() {
  const {t,update}=useAccount()
  const navigate=useNavigate()
  const {state}=useLocation()
  return <>
    <h1>{t('Welcome back','फेरि स्वागत छ')}</h1>
    <Action path="/auth/login" label={t('Sign in','लग इन')} done={async()=>{
      await update(true)
      navigate(state?.from||'/account',{replace:true})
    }}>
      <Identifier/>
      <Field name="password" type="password" maxLength={256} autoComplete="current-password" label={t('Password','पासवर्ड')}/>
    </Action>
    <Link className="text-link" to="/recovery">{t('Forgot password?','पासवर्ड बिर्सनुभयो?')}</Link>
    <p>{t('New here?','नयाँ हुनुहुन्छ?')} <Link state={state} className="text-link" to="/register">{t('Create account','खाता बनाउनुहोस्')}</Link></p>
  </>
}
