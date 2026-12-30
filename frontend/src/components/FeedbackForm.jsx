import {useAccount} from '../services/auth'
import {moderation,tags} from '../services/feedback'
export default function FeedbackForm({op,position}){
  const {t}=useAccount()
  const d=op.data
  const review=d.feedback.find(x=>x.position===position)
  const title=position===-1?d.community:d.lines.find(x=>x.position===position)?.title
  const editable=d.eligible.includes(position)&&(!review||(review.state!=='withdrawn'&&d.now<review.created+604800))
  return <details key={review?.version}><summary>{t('Feedback','प्रतिक्रिया')} · {title} {review&&' · '+t(...moderation[review.state])}</summary>
    {editable&&<form onSubmit={e=>{
      e.preventDefault()
      const form=new FormData(e.currentTarget)
      const values={score:Number(form.get('score')),tags:form.getAll('tags'),comment:form.get('comment'),publish:form.has('publish')}
      if(review)op.act('/feedback/'+review.id,{...values,version:review.version},undefined,'PATCH')
      else op.act('/feedback',{...values,part:d.part_id,position})
    }}>
      <label>{t('Rating','मूल्याङ्कन')}
        <select required name="score" defaultValue={review?.score||''}><option value="">—</option>
          {[1,2,3,4,5].map(x=><option key={x} value={x}>{x} {'★'.repeat(x)}</option>)}
        </select>
      </label>
      <fieldset><legend>{t('Experience','अनुभव')}</legend>
        {Object.entries(tags).map(([k,v])=><label key={k}><input type="checkbox" value={k} name="tags" defaultChecked={JSON.parse(review?.tags||'[]').includes(k)}/> {t(...v)}</label>)}
      </fieldset>
      <label>{t('Comment without personal information','व्यक्तिगत जानकारी नराखी टिप्पणी')}<input name="comment" maxLength={400} defaultValue={review?.comment}/></label>
      <label><input name="publish" type="checkbox"/> {t('Allow anonymous publication after moderation','समीक्षापछि नामबिना प्रकाशन गर्न अनुमति')}</label>
      <button className="primary" disabled={op.busy}>{t('Save feedback','प्रतिक्रिया राख्नुहोस्')}</button>
    </form>}
    {review&&review.state!=='withdrawn'&&<button className="secondary" disabled={op.busy} onClick={()=>op.act('/feedback/'+review.id,{version:review.version,withdraw:true},undefined,'PATCH')}>{t('Withdraw feedback','प्रतिक्रिया फिर्ता लिनुहोस्')}</button>}
  </details>
}
