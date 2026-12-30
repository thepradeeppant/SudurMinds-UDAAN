import {Link} from 'react-router'
import {useAccount,useResource} from '../services/auth'
import {money,modes} from '../services/planner'
import {dateTime} from '../services/marketplace'
import {path,removePlan} from '../services/itineraries'
import {Status} from '../components/Forms'
import {useState} from 'react'

export default function SavedItineraries(){
  const {t,language,update}=useAccount()
  const data=useResource('/itineraries')
  const [failed,error]=useState(false)
  async function remove(item){
    if(!window.confirm(t('Delete this saved itinerary?','यो यात्रा योजना हटाउने?')))return
    try{await removePlan(item);await update()}catch{error(true)}
  }
  return <><h1>{t('My itineraries','मेरा यात्रा योजना')}</h1>
    <Status data={data}/>
    {failed&&<p role="alert">{t('Unable to delete. Reload and retry.','हटाउन सकिएन। फेरि प्रयास गर्नुहोस्।')}</p>}
    {data?.itineraries&&<p>{data.itineraries.length} / 10 · {t('Saved until 90 days after each trip.','यात्रापछि ९० दिनसम्म सुरक्षित।')}</p>}
    {data?.itineraries?.length===0&&<p role="status" className="view-empty">{t('Choose a route and save your itinerary to review costs or request a booking here.','मार्ग रोजेर योजना राख्नुहोस्। यहाँ खर्च हेर्न र बुकिङ अनुरोध गर्न सकिन्छ।')}</p>}
    {data?.itineraries?.map(x=><article className="empty" key={x.public_id}>
      <h2><Link className="text-link" to={path(x.public_id)}>{x.name}</Link></h2>
      <p>{x.start_day} – {x.end_day} · {x.travellers} {t('travellers','यात्री')}</p>
      <p>{t(...modes[x.mode])} · {money(x.total)} / {money(x.budget)}</p>
      <p>{dateTime(x.updated_at*1000,language)} · {x.issues.includes('past')?t('Past trip','बितेको यात्रा'):x.changed?t('Changes detected','परिवर्तन भेटियो'):x.issues.length?t('Incomplete','अपूर्ण'):t('Ready to review','समीक्षाका लागि तयार')}</p>
      <div className="row"><Link className="secondary" to={path(x.public_id)}>{t('Open and revalidate','खोलेर जाँच्नुहोस्')}</Link>
        <Link className="primary" to={'/bookings/review/'+x.public_id}>{t('Booking review','बुकिङ समीक्षा')}</Link>
        <button className="text-link" onClick={()=>remove(x)}>{t('Delete','हटाउनुहोस्')}</button></div>
    </article>)}
    <Link className="text-link" to="/plan">{t('Plan a route','मार्ग बनाउनुहोस्')} →</Link>
  </>
}
