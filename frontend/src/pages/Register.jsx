import { useState } from 'react'
import { Link, useNavigate,useLocation } from 'react-router'
import { Action, Codes, Field, Identifier, Language, Password } from '../components/Forms'
import { useAccount } from '../services/auth'

export default function Register(){
  const {t,language,update}=useAccount()
  const [codes,set]=useState(null)
  const navigate=useNavigate()
  const {state}=useLocation()
  return <>
    <h1>{t('Create account','खाता बनाउनुहोस्')}</h1>
    {codes ? <Codes codes={codes} close={()=>navigate(state?.from||'/account',{replace:true})}/> : <>
      <Action path="/auth/register" label={t('Create account','खाता बनाउनुहोस्')} done={async data=>{
        set(data.codes)
        await update(true)
      }}>
        <Field name="display_name" autoComplete="nickname" label={t('Display name','देखिने नाम')}/>
        <Identifier/>
        <Password/>
        <Language value={language}/>
      </Action>
      <Link state={state} className="text-link" to="/login">{t('Already registered? Sign in','खाता छ? लग इन गर्नुहोस्')}</Link>
    </>}
  </>
}
