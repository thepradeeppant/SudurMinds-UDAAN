import { useEffect, useRef, useState } from 'react'
import { Link, NavLink, Outlet, useLocation } from 'react-router'
import { api, useAccount } from '../services/auth'

export default function AccountLayout() {
  const { user, t } = useAccount()
  const {pathname}=useLocation()
  const ref=useRef(null)
  const [error,setError]=useState(false)
  useEffect(()=>{ref.current?.focus()},[pathname])
  const has = role => user?.memberships.some(m=>m.role===role && m.status==='active')
  const nav=[
    ['/account',t('Profile','प्रोफाइल')],
    ['/itineraries',t('My itineraries','मेरा यात्रा योजना')],
    ['/requests',t('My requests','मेरा अनुरोध')],
    ['/trips',t('My trips','मेरा यात्रा')],
    ['/payments',t('Payments','भुक्तानी')],
    has('provider')&&['/provider/earnings',t('My earnings','मेरो आम्दानी')],
    has('coordinator')&&['/coordinator/earnings',t('Earnings & impact','आम्दानी र प्रभाव')],
    !!user?.is_admin&&['/administration/finance',t('Financial review','आर्थिक समीक्षा')],
    !!user?.is_admin&&user.rehearsal&&['/administration/imports',t('Import approvals','आयात स्वीकृति')],
    has('provider')&&['/provider/tasks',t('My work','मेरो काम')],
    has('coordinator')&&['/coordinator/operations',t('Community operations','समुदाय व्यवस्थापन')],
    !!user?.is_admin&&['/moderation/feedback',t('Feedback moderation','प्रतिक्रिया समीक्षा')],
    !!user?.is_admin&&['/disputes',t('Disputes','विवाद')],
    ['/requests/new',t('Group request','समूह अनुरोध')],
    ['/notifications',t('Notifications','सूचना')],
    has('coordinator') && ['/coordinator/requests',t('Coordinator inbox','संयोजकको इनबक्स')],
    ['/security',t('Security','सुरक्षा')],
    ['/memberships',t('Memberships','सदस्यता')],
    ['/invitation',t('Accept invitation','निमन्त्रणा स्वीकार्नुहोस्')],
    has('provider') && ['/provider',t('My services','मेरो सेवा')],
    has('coordinator') && ['/coordinator',t('Coordination','समन्वय')],
    !!user?.is_admin && ['/admin',t('Administration','प्रशासन')],
    (user?.is_admin || has('coordinator')) && ['/audit',t('Activity log','गतिविधि विवरण')],
  ].filter(Boolean)
  async function signOut() {
    try {
      await api('/auth/logout','POST')
      window.location.replace('/')
    } catch {setError(true)}
  }
  return <main className="workspace">
    <div className="frame grid gap-6 md:grid-cols-[14rem_1fr]">
      <nav aria-label={t('Account','खाता')}>
        <Link to="/explore">← {t('Browse offerings','सेवा हेर्नुहोस्')}</Link>
        {nav.map(([path,label])=><NavLink end key={path} to={path}>{label}</NavLink>)}
        <button onClick={signOut}>{t('Sign out','लग आउट')}</button>
        {error && <p role="alert">{t('Could not sign out. Retry.','लग आउट भएन। फेरि प्रयास गर्नुहोस्।')}</p>}
      </nav>
      <div className="panel min-w-0" ref={ref} tabIndex={-1}><Outlet /></div>
    </div>
  </main>
}
