import {Link,useParams} from 'react-router'
import {useAccount} from '../services/auth'
import {useTasks,tripPath,waiting,active,ended} from '../services/workflows'
import {Status} from '../components/Forms'
import WorkflowStatus from '../components/WorkflowStatus'
import ConnectionNotice from '../components/ConnectionNotice'
import ServiceCompletion from '../components/ServiceCompletion'
import CancellationForm from '../components/CancellationForm'
import FeedbackForm from '../components/FeedbackForm'
import WorkflowTimeline from '../components/WorkflowTimeline'
import BookingConfirmation from './BookingConfirmation'
import ProductPickup from './ProductPickup'

export default function TripDetails({local=false}){
  const {id}=useParams()
  const {t}=useAccount()
  const path=tripPath(id,local)
  const op=useTasks(path)
  const d=op.data
  const stamp=d?.now
  const live=active.includes(d?.state)
  const canCancel=waiting.includes(d?.state)||(live&&stamp<d.starts)
  const work=d?.items?.filter(i=>!ended.includes(i.state))||[]
  return <div className="rq wf">
    <div className="row">
      <Link className="text-link" to={local?'/coordinator/operations':'/trips'}>← {local?t('Community operations','समुदाय व्यवस्थापन'):t('My trips','मेरा यात्रा')}</Link>
      <Link className="text-link" to="/disputes">{t('Disputes','विवाद')}</Link>
    </div>
    <ConnectionNotice op={op}/><Status data={d}/>
    {d?.items&&<>
      <p className="eyebrow">{d.reference} · {t('Nepal time','नेपाल समय')}</p>
      <div className="row"><h1>{d.community}</h1><WorkflowStatus state={d.state}/></div>
      {local&&(waiting.includes(d.state)||d.state==='expired')&&<Link className="text-link" to={'/coordinator/requests/'+id+'/allocation'}>{t('Manage allocation','बाँडफाँट व्यवस्थापन')} →</Link>}
      {d.state==='revised'&&<Link className="text-link" to={local?'/coordinator/requests/'+id:'/requests'}>{t('Review request','अनुरोध जाँच्नुहोस्')}</Link>}
      <BookingConfirmation op={op} local={local}/>
      {d.confirmed_at&&<Link className="text-link" to={local?'/coordinator/payments':'/trips/'+id+'/payments'}>{t('View payments','भुक्तानी हेर्नुहोस्')} →</Link>}
      {live&&<ProductPickup op={op} local={local}/>}
      <h2>{local?t('Assigned work','बाँडिएको काम'):t('Services and pickup','सेवा र सङ्कलन')}</h2>
      {d.items.filter(i=>local||!['declined','released','expired'].includes(i.state)).map(i=><ServiceCompletion key={i.id} item={i} op={op} role={local?'coordinator':'traveller'}/>)}
      {canCancel&&<CancellationForm op={op} path={path+'/cancel'} label={t('Cancel booking','बुकिङ रद्द गर्नुहोस्')} hint={t('No cancellation charge. This releases the remaining reservations.','रद्द शुल्क लाग्दैन। बाँकी रोक्का फुकुवा हुन्छ।')}/>}
      {local&&(live||waiting.includes(d.state))&&<CancellationForm op={op} path={path+'/suspend'} label={t('Suspend','स्थगित गर्नुहोस्')}/>}
      {local&&d.state==='suspended'&&<CancellationForm op={op} path={path+'/resume'} label={t('Resume','पुनः सुरु')}/>}
      {local&&live&&stamp>=d.starts+1800&&work.every(i=>['accepted','ready'].includes(i.state))&&<CancellationForm op={op} path={path+'/no-show'} label={t('Review and record no-show','जाँचेर अनुपस्थिति लेख्नुहोस्')}/>}
      {!local&&[...new Set([...d.eligible,...d.feedback.map(x=>x.position)])].map(pos=><FeedbackForm key={pos} op={op} position={pos}/>)}
      <WorkflowTimeline data={d}/>
    </>}
  </div>
}
