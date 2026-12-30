import {useAccount} from '../services/auth'
import {useTasks} from '../services/workflows'
import {reviewPath,moderation,tags} from '../services/feedback'
import ConnectionNotice from '../components/ConnectionNotice'
import DeliveryStatus from '../components/DeliveryStatus'
import {Status} from '../components/Forms'
export default function FeedbackModeration(){
  const {t}=useAccount()
  const op=useTasks('/moderation/feedback')
  const choices={approved:['hidden'],hidden:['approved','rejected'],pending:['approved','rejected']}
  const actions={approved:t('Approve','स्वीकृत गर्नुहोस्'),hidden:t('Hide','लुकाउनुहोस्'),rejected:t('Reject','अस्वीकार')}
  return <div className="rq wf">
    <h1>{t('Feedback moderation','प्रतिक्रिया समीक्षा')}</h1>
    <DeliveryStatus/>
    <ConnectionNotice op={op}/><Status data={op.data}/>
    {op.data?.turns?.map(x=><section className="wf-card" key={'turn'+x.id}>
      <h2>{t('Rotation correction','पालो सुधार')} · {x.provider}</h2>
      <p>{x.title} · {x.reason}</p>
      <form onSubmit={e=>{e.preventDefault();op.act('/moderation/turns/'+x.id+'/review',{reason:e.currentTarget.elements.reason.value,decision:e.nativeEvent.submitter.value})}}>
        <label>{t('Review reason','समीक्षा कारण')}<input name="reason" required maxLength={160}/></label>
        <div className="row">{['approved','rejected'].map(k=><button key={k} disabled={op.busy} className="secondary" value={k}>{actions[k]}</button>)}</div>
      </form>
    </section>)}
    {op.data?.items?.length===0&&<p>{t('No feedback to review.','समीक्षा गर्न प्रतिक्रिया छैन।')}</p>}
    {op.data?.items?.map(x=><section className="wf-card" key={x.id+x.version}>
      <h2>{x.score} / 5 · {t(...moderation[x.state])}</h2><p>{x.comment}</p>
      <p>{JSON.parse(x.tags).map(k=>t(...tags[k])).join(' · ')}</p>
      <form onSubmit={e=>{e.preventDefault();op.act(reviewPath(x.id),{version:x.version,reason:e.currentTarget.elements.reason.value,decision:e.nativeEvent.submitter.value},undefined,'POST',true)}}>
        <label>{t('Review reason','समीक्षा कारण')}<input name="reason" required maxLength={200}/></label>
        <div className="row">{choices[x.state].map(k=><button disabled={op.busy} className="secondary" key={k} value={k}>{actions[k]}</button>)}</div>
      </form>
    </section>)}
  </div>
}
