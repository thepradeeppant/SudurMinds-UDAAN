import {useAccount} from '../services/auth'
import {dateTime} from '../services/marketplace'
import {holdPath} from '../services/reservations'

export default function ReservationStatus({hold:r,op}){
  const {t,language}=useAccount()
  return <>
    {r.state==='held'&&<small>{t('Held until','रोक्का अवधि')} {dateTime(r.expires_at*1000,language)} · {t('Nepal time','नेपाल समय')}</small>}
    <details><summary>{t('Manage reservation','रोक्का व्यवस्थापन')}</summary>
      <form onSubmit={e=>{
        e.preventDefault()
        const action=e.nativeEvent.submitter?.value
        if(action&&window.confirm(t('Apply this reservation change?','रोक्का परिवर्तन गर्ने?')))op.send(holdPath(r.id,action),{note:e.currentTarget.elements.note.value})
      }}>
        <label>{t('Reason','कारण')}<input name="note" maxLength={300} required/></label>
        <div className="row">
          <button disabled={op.busy} className="secondary" value="release">{t('Release','फुकुवा')}</button>
          {r.state==='held'&&!r.extended&&r.expires_at<r.cutoff&&<button className="primary" disabled={op.busy} value="extend">{t('Extend once','एक पटक थप्नुहोस्')}</button>}
        </div>
      </form>
    </details>
  </>
}
