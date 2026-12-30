import { useEffect, useRef, useState } from 'react'
import { Link, NavLink, Outlet, useLocation } from 'react-router'
import { api, useAccount } from '../services/auth'

export default function AccountLayout() {
  const { user, t } = useAccount()
  const {pathname}=useLocation()
  const ref=useRef(null)
  const [menu,setMenu]=useState(null)
  const expanded=menu===pathname
  const [error,setError]=useState(false)
  useEffect(()=>{ref.current?.focus()},[pathname])
  const has = role => user?.memberships.some(m=>m.role===role && m.status==='active')
  const sections=[
    [t('Travel','यात्रा'),[
      ['/itineraries',t('My itineraries','मेरा यात्रा योजना')],
      ['/requests',t('My requests','मेरा अनुरोध')],
      ['/trips',t('My trips','मेरा यात्रा')],
      ['/payments',t('Payments','भुक्तानी')],
      ['/requests/new',t('Group request','समूह अनुरोध')],
      ['/notifications',t('Notifications','सूचना')],
    ]],
    [t('Community work','सामुदायिक काम'),[
      has('provider')&&['/provider/earnings',t('My earnings','मेरो आम्दानी')],
      has('coordinator')&&['/coordinator/earnings',t('Earnings & impact','आम्दानी र प्रभाव')],
      !!user?.is_admin&&['/administration/finance',t('Financial review','आर्थिक समीक्षा')],
      !!user?.is_admin&&user.rehearsal&&['/administration/imports',t('Import approvals','आयात स्वीकृति')],
      has('provider')&&['/provider/tasks',t('My work','मेरो काम')],
      has('coordinator')&&['/coordinator/operations',t('Community operations','समुदाय व्यवस्थापन')],
      !!user?.is_admin&&['/moderation/feedback',t('Feedback moderation','प्रतिक्रिया समीक्षा')],
      !!user?.is_admin&&['/disputes',t('Disputes','विवाद')],
      has('coordinator') && ['/coordinator/requests',t('Coordinator inbox','संयोजकको इनबक्स')],
      has('provider') && ['/provider',t('My services','मेरो सेवा')],
      has('coordinator') && ['/coordinator',t('Coordination','समन्वय')],
      !!user?.is_admin && ['/admin',t('Administration','प्रशासन')],
      (user?.is_admin || has('coordinator')) && ['/audit',t('Activity log','गतिविधि विवरण')],
    ]],
    [t('My account','मेरो खाता'),[
      ['/account',t('Profile','प्रोफाइल')],
      ['/security',t('Security','सुरक्षा')],
      ['/memberships',t('Memberships','सदस्यता')],
      ['/invitation',t('Accept invitation','निमन्त्रणा स्वीकार्नुहोस्')],
    ]],
  ]
  async function signOut() {
    if(!window.confirm(t('Sign out of Sajha Yatra?','साझा यात्राबाट लग आउट गर्ने?')))return
    try {
      await api('/auth/logout','POST')
      window.location.replace('/')
    } catch {setError(true)}
  }
  return <main className="workspace">
    <div className="frame grid gap-6 md:grid-cols-[14rem_1fr]">
      <div className="account-menu">
        <button type="button" className="account-toggle" aria-expanded={expanded} aria-controls="account-links" onClick={()=>setMenu(expanded?null:pathname)}>
          {t('Account menu','खाता मेनु')} <span aria-hidden="true">{expanded?'−':'+'}</span>
        </button>
        <nav id="account-links" aria-label={t('Account','खाता')} onClick={e=>{if(e.target.closest('a'))setMenu(null)}}>
          <Link to="/explore">← {t('Browse offerings','सेवा हेर्नुहोस्')}</Link>
          {sections.map(([title,links])=>{
            const visible=links.filter(Boolean)
            return visible.length>0&&<div className="account-section" key={title}>
              <strong>{title}</strong>
              {visible.map(([path,label])=><NavLink end key={path} to={path}>{label}</NavLink>)}
            </div>
          })}
          <button onClick={signOut}>{t('Sign out','लग आउट')}</button>
          {error && <p role="alert">{t('Could not sign out. Retry.','लग आउट भएन। फेरि प्रयास गर्नुहोस्।')}</p>}
        </nav>
      </div>
      <div className="panel min-w-0" ref={ref} tabIndex={-1}><Outlet /></div>
    </div>
  </main>
}
