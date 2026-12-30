import { lazy, Suspense, useEffect, useState } from 'react'
import { BrowserRouter, Link, Navigate, Route, Routes, useLocation } from 'react-router'
import { AccountContext, api } from './services/auth'
import { translations } from './translations'
import Header from './components/Header'
import ConnectionStatus from './components/ConnectionStatus'
import AccountLayout from './components/AccountLayout'
import ProtectedRoute from './components/ProtectedRoute'
import { Entry } from './components/Forms'
import Home from './pages/Home'
import Login from './pages/Login'
import Register from './pages/Register'
import Recovery from './pages/Recovery'
import Invitation from './pages/Invitation'
import Profile from './pages/Profile'
import Security from './pages/Security'
import Memberships from './pages/Memberships'
import Provider from './pages/Provider'
import Explore from './pages/Explore'
import Communities from './pages/Communities'
import Community from './pages/Community'
import Listing from './pages/Listing'
import './journey.css'
import SavedItineraries from './pages/SavedItineraries'
import MyRequests from './pages/MyRequests'
import RequestDetails from './pages/RequestDetails'
import Notifications from './pages/Notifications'
import './itinerary.css'
import './requests.css'
import './allocation.css'
import './workflows.css'
const Coordinator=lazy(()=>import('./pages/Coordinator'))
const Administration=lazy(()=>import('./pages/Administration'))
const Audit=lazy(()=>import('./pages/Audit'))
const ManageCommunity=lazy(()=>import('./pages/ManageCommunity'))
const ManageListings=lazy(()=>import('./pages/ManageListings'))
const ReviewQueue=lazy(()=>import('./pages/ReviewQueue'))
const ImportPreview=lazy(()=>import('./pages/ImportPreview'))
const MeetingPoints=lazy(()=>import('./pages/MeetingPoints'))
const ItineraryPreferences=lazy(()=>import('./pages/ItineraryPreferences'))
const CompareItineraries=lazy(()=>import('./pages/CompareItineraries'))
const ItineraryEditor=lazy(()=>import('./pages/ItineraryEditor'))
const BookingReview=lazy(()=>import('./pages/BookingReview'))
const CustomRequest=lazy(()=>import('./pages/CustomRequest'))
const CoordinatorInbox=lazy(()=>import('./pages/CoordinatorInbox'))
const CoordinatorRequest=lazy(()=>import('./pages/CoordinatorRequest'))
const QuoteEditor=lazy(()=>import('./pages/QuoteEditor'))
const AllocationWorkspace=lazy(()=>import('./pages/AllocationWorkspace'))
const AllocationHistory=lazy(()=>import('./pages/AllocationHistory'))
const CollectiveParticipation=lazy(()=>import('./pages/CollectiveParticipation'))
const RotationSettings=lazy(()=>import('./pages/RotationSettings'))
const OfferingSpecifications=lazy(()=>import('./pages/OfferingSpecifications'))
const PlanRoute=lazy(()=>import('./pages/PlanRoute'))
const MyTrips=lazy(()=>import('./pages/MyTrips'))
const EarningsDashboard=lazy(()=>import('./pages/EarningsDashboard'))
const MyEarnings=lazy(()=>import('./pages/MyEarnings'))
const TripPayments=lazy(()=>import('./pages/TripPayments'))
const FinancialReview=lazy(()=>import('./pages/FinancialReview'))
const PilotImports=lazy(()=>import('./pages/PilotImports'))
const ImportApproval=lazy(()=>import('./pages/ImportApproval'))
const MyWork=lazy(()=>import('./pages/MyWork'))
const CommunityOperations=lazy(()=>import('./pages/CommunityOperations'))
const TripDetails=lazy(()=>import('./pages/TripDetails'))
const AssignmentDetails=lazy(()=>import('./pages/AssignmentDetails'))
const Disputes=lazy(()=>import('./pages/Disputes'))
const FeedbackModeration=lazy(()=>import('./pages/FeedbackModeration'))

function Footer({ text, user, t }) {
  const {pathname} = useLocation()
  return <footer>
    <div className="frame flex flex-wrap items-center gap-4">
      <span className="mr-auto">{text.pilot}</span>
      {!user && pathname === '/' && <Link className="text-link" to="/register">{t('Create account','खाता बनाउनुहोस्')}</Link>}
      <ConnectionStatus text={text} />
    </div>
  </footer>
}

export default function App() {
  const [language,setLanguage]=useState('en')
  const [user,setUser]=useState()
  const [revision,setRevision]=useState(0)
  const [draft,setDraft]=useState(null)
  const text=translations[language]
  const t=(en,ne)=>language==='ne'?ne:en
  useEffect(()=>{
    document.documentElement.lang=language
    document.title=text.name
  },[language,text])
  useEffect(()=>{
    let live=true
    let timeout
    const expire=()=>{clearTimeout(timeout);setUser(null)}
    const arm=event=>{
      clearTimeout(timeout)
      timeout=setTimeout(expire,event.detail*1000)
    }
    window.addEventListener('session-deadline',arm)
    window.addEventListener('session-ended',expire)
    api('/auth/me','GET',undefined,false).then(account=>{
      if (live) {setUser(account);setLanguage(account.preferred_language)}
    }).catch(()=>{if(live)expire()})
    return ()=>{
      live=false
      clearTimeout(timeout)
      window.removeEventListener('session-deadline',arm)
      window.removeEventListener('session-ended',expire)
    }
  },[])
  async function update(preference=false){
    const current=await api('/auth/me')
    setUser(current)
    if(preference)setLanguage(current.preferred_language)
    setRevision(n=>n+1)
  }
  return <BrowserRouter><AccountContext.Provider value={{user,setUser,update,revision,text,t,language,setLanguage,draft,setDraft}}>
    <div className="shell flex min-h-svh flex-col" lang={language}>
      <Header />
      <Suspense fallback={<p className="frame load-state" role="status">{t('Loading…','लोड हुँदै छ…')}</p>}><Routes>
        <Route path="/" element={<Home/>}/>
        <Route path="/plan" element={<PlanRoute/>}/>
        <Route path="/itinerary" element={<ItineraryPreferences/>}/>
        <Route path="/itinerary/compare" element={<CompareItineraries/>}/>
        <Route path="/itinerary/edit" element={<ItineraryEditor/>}/>
        <Route path="/explore" element={<Explore/>}/>
        <Route path="/communities" element={<Communities/>}/>
        <Route path="/communities/:id" element={<Community/>}/>
        <Route path="/listing/:id" element={<Listing/>}/>
        <Route element={<Entry/>}>
          <Route path="login" element={<Login/>}/>
          <Route path="register" element={<Register/>}/>
          <Route path="recovery" element={<Recovery/>}/>
        </Route>
        <Route element={<ProtectedRoute/>}>
          <Route path="itineraries/:id" element={<ItineraryEditor/>}/>
          <Route element={<AccountLayout/>}>
            <Route path="bookings/review/:id" element={<BookingReview/>}/>
            <Route path="requests/new" element={<CustomRequest/>}/>
            <Route path="requests" element={<MyRequests/>}/>
            <Route path="requests/:id" element={<RequestDetails/>}/>
            <Route path="requests/:id/amend" element={<BookingReview amend/>}/>
            <Route path="notifications" element={<Notifications/>}/>
            <Route path="trips" element={<MyTrips/>}/>
            <Route path="trips/:id" element={<TripDetails/>}/>
            <Route path="trips/:id/payments" element={<TripPayments/>}/>
            <Route path="payments" element={<TripPayments/>}/>
            <Route path="disputes" element={<Disputes/>}/>
            <Route element={<ProtectedRoute role="admin"/>}>
              <Route path="moderation/feedback" element={<FeedbackModeration/>}/>
              <Route path="administration/finance" element={<FinancialReview/>}/>
              <Route path="administration/imports" element={<ImportApproval/>}/>
            </Route>
            <Route element={<ProtectedRoute role="provider"/>}>
              <Route path="provider/tasks" element={<MyWork/>}/>
              <Route path="provider/earnings" element={<MyEarnings/>}/>
              <Route path="provider/tasks/:id" element={<AssignmentDetails/>}/>
            </Route>
            <Route path="coordinator/rotation/:id" element={<RotationSettings/>}/>
            <Route path="coordinator/specifications/:id" element={<OfferingSpecifications/>}/>
            <Route element={<ProtectedRoute role="provider"/>}><Route path="provider/participation" element={<CollectiveParticipation/>}/></Route>
            <Route element={<ProtectedRoute role="coordinator"/>}>
              <Route path="coordinator/requests/:id/allocation" element={<AllocationWorkspace/>}/>
              <Route path="coordinator/requests/:id/allocation/history" element={<AllocationHistory/>}/>
              <Route path="coordinator/requests" element={<CoordinatorInbox/>}/>
              <Route path="coordinator/operations" element={<CommunityOperations/>}/>
              {['earnings','payments','settlements','impact','corrections'].map(k=><Route key={k} path={'coordinator/'+k} element={<EarningsDashboard/>}/>)}
              <Route path="coordinator/imports" element={<PilotImports/>}/>
              <Route path="workflows/:id" element={<TripDetails local/>}/>
              <Route path="coordinator/requests/:id" element={<CoordinatorRequest/>}/>
              <Route path="coordinator/requests/:id/quote" element={<QuoteEditor/>}/>
            </Route>
            <Route path="itineraries" element={<SavedItineraries/>}/>
            <Route path="account" element={<Profile/>}/>
            <Route path="security" element={<Security/>}/>
            <Route path="invitation" element={<Invitation/>}/>
            <Route path="memberships" element={<Memberships/>}/>
            <Route path="manage/:id" element={<ManageListings/>}/>
            <Route path="manage-community/:id" element={<ManageCommunity/>}/>
            <Route path="reviews/:id" element={<ReviewQueue/>}/>
            <Route path="meeting-points/:id" element={<MeetingPoints/>}/>
            <Route path="import/:id" element={<ImportPreview/>}/>
            <Route path="audit" element={<Audit/>}/>
            <Route element={<ProtectedRoute role="provider"/>}><Route path="provider" element={<Provider/>}/></Route>
            <Route element={<ProtectedRoute role="coordinator"/>}><Route path="coordinator" element={<Coordinator/>}/></Route>
            <Route element={<ProtectedRoute role="admin"/>}><Route path="admin" element={<Administration/>}/></Route>
          </Route>
        </Route>
        <Route path="*" element={<Navigate replace to="/"/>}/>
      </Routes></Suspense>
      <Footer text={text} user={user} t={t} />
    </div>
  </AccountContext.Provider></BrowserRouter>
}
