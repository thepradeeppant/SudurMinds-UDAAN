import { useState } from 'react'
import { Link, Outlet } from 'react-router'
import { api, useAccount } from '../services/auth'

export function Entry() {
  const {t}=useAccount()
  return <main className="entry">
    <div className="frame"><div className="panel">
      <Link className="text-link" to="/">← {t('Home','गृहपृष्ठ')}</Link>
      <Outlet />
    </div></div>
  </main>
}

export function Field({label,name,type='text',...props}) {
  const [show,toggle]=useState(false)
  const {t}=useAccount()
  return <div className="control">
    <label>{label}<input required name={name} type={show?'text':type} maxLength={80} {...props}/></label>
    {type==='password' && <button type="button" className="toggle" aria-label={(show?t('Hide','लुकाउनुहोस्'):t('Show','देखाउनुहोस्'))+' '+label}
      aria-pressed={show} onClick={()=>toggle(!show)}>{show?t('Hide','लुकाउनुहोस्'):t('Show','देखाउनुहोस्')}</button>}
  </div>
}

export function Password({current=false}) {
  const {t}=useAccount()
  return <Field type="password" name={current?'current_password':'password'} minLength={current?1:8}
    maxLength={256} autoComplete={current?'current-password':'new-password'}
    label={current?t('Current password','हालको पासवर्ड'):t('Password (8+ characters)','पासवर्ड (कम्तीमा ८ अक्षर)')}/>
}

export function Identifier() {
  const {t}=useAccount()
  return <Field name="identifier" maxLength={254} autoComplete="username" label={t('Email or phone','इमेल वा फोन')}/>
}

export function Language({value}) {
  const {t}=useAccount()
  return <label>{t('Preferred language','रोजेको भाषा')}
    <select name="preferred_language" defaultValue={value}>
      <option lang="en" value="en">English</option><option lang="ne" value="ne">नेपाली</option>
    </select>
  </label>
}

export function Status({data}) {
  const {t}=useAccount()
  if (!data) return <p className="load-state" role="status">{t('Loading…','लोड हुँदै छ…')}</p>
  if (data.failed) return <p className="view-empty" role="alert">{t('Unable to load. Check your access or try again.','पहुँच जाँच्नुहोस् वा फेरि प्रयास गर्नुहोस्।')}</p>
  return null
}

export function Action({path,method='POST',label,children,values,done,confirm,refresh=false}) {
  const {t,update}=useAccount()
  const [status,setStatus]=useState(null)
  const [busy,setBusy]=useState(false)
  async function submit(e){
    e.preventDefault()
    if(busy || (confirm && !window.confirm(confirm))) return
    const form=e.currentTarget
    const data=Object.fromEntries(new FormData(form))
    setBusy(true)
    setStatus(null)
    try {
      const result=await api(path,method,values?values(data):data)
      form.reset()
      if(done) await done(result,data)
      if(refresh) await update()
      setStatus(200)
    } catch(error){ setStatus(error.status || 500) }
    finally {setBusy(false)}
  }
  const errors={
    400:t('Check the details and code, then try again.','विवरण र कोड जाँचेर फेरि प्रयास गर्नुहोस्।'),
    401:t('Check your sign-in details.','लग इन विवरण जाँच्नुहोस्।'),
    403:t('Check your permission or current password.','अनुमति वा हालको पासवर्ड जाँच्नुहोस्।'),
    404:t('Record unavailable.','विवरण उपलब्ध छैन।'),
    409:path.endsWith('/availability')?t('Check for overlapping slots or reload the latest schedule.','समय जुधेको छ कि जाँच्नुहोस् वा नयाँ तालिका खोल्नुहोस्।'):t('This record already exists or has changed.','यो विवरण पहिले नै छ वा बदलिएको छ।'),
    413:t('Reduce the file size or row count.','फाइलको आकार वा पङ्क्ति घटाउनुहोस्।'),
    422:t('Choose a longer, less common password.','लामो र कम प्रयोग हुने पासवर्ड रोज्नुहोस्।'),
    429:t('Too many attempts. Wait ten minutes.','धेरै प्रयास भयो। दस मिनेट पर्खनुहोस्।'),
  }
  return <form onSubmit={submit}>
    {children}
    <button className={children?'primary':'secondary'} disabled={busy}>{busy?t('Please wait…','पर्खनुहोस्…'):label}</button>
    {status===200 && <p role="status">{t('Done','सम्पन्न')}</p>}
    {status>200 && <p role="alert">{errors[status]||t('Connection unavailable. Try again.','जडान भएन। फेरि प्रयास गर्नुहोस्।')}</p>}
  </form>
}

export function Codes({codes,close}){
  const {t}=useAccount()
  return <section className="codes" role="status">
    <h2>{t('Save these codes privately','कोड सुरक्षित राख्नुहोस्')}</h2>
    <p>{t('Each works once. They will disappear when you leave this page.','प्रत्येक कोड एक पटक चल्छ। पृष्ठ छोडेपछि यी देखिँदैनन्।')}</p>
    {codes.map(code=><code key={code}>{code}</code>)}
    <button className="primary" onClick={close}>{t('Continue','अगाडि बढ्नुहोस्')}</button>
  </section>
}
