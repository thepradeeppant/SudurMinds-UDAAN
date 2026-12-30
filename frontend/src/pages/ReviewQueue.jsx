import {useParams} from 'react-router'
import {useAccount,useResource} from '../services/auth'
import {categories,money,scopeLabels,states,clock,weekdays,local} from '../services/marketplace'
import {Action,Field,Status} from '../components/Forms'
import {Description} from '../components/ListingCard'

function Review({item}){
  const {t,language}=useAccount()
  const days=weekdays(language)
  const other=local(item.content,language).lang===item.content.language?item.content.alt_description:item.content.description
  const version=item.version
  const path='/reviews/'+item.public_id+'/decision'
  const decisions={pending:['changes'],published:['changes','suspended','unpublished'],suspended:['draft']}
  return <details>
    <summary>{item.content.title} · {t(...states[item.state])}</summary>
    <p>{item.provider_name} · {item.kind==='community'?t('Community','समुदाय'):item.category?t(...categories[item.category]):t('Provider','प्रदायक')}</p>
    <Description item={item.content}/>
    {item.content.alt_title&&<p>{item.content.alt_title} · {other}</p>}
    {item.content.image&&<p>{t('Image ID','तस्बिर सङ्केत')} · {item.content.image} · {item.content.image_alt}</p>}
    {item.category&&<>
      <strong>{money(item,t)}</strong>
      <p>{t('Check recipient, interest and occupancy','प्राप्तकर्ता, रुचि र क्षमता जाँच्नुहोस्')} · {item.beneficiary} · {item.interest} · {item.occupancy||'—'} {item.dietary}</p>
      <p>{t('Duration (min), group size, notice (h), preparation (min)','अवधि, समूह, सूचना, तयारी')} · {item.duration} · {item.minimum}–{item.capacity} · {item.notice} · {item.preparation}</p>
      {item.content.rooms&&<p>{item.content.rooms} {t('rooms','कोठा')} · {item.content.beds} {t('beds','ओछ्यान')}</p>}
      {item.point&&<p>{item.point} · {item.instructions} · {item.quantity} {item.measure}</p>}
      {item.slots.map((s,i)=><p key={i}>{s.first_day} – {s.last_day} · {s.weekday!==null&&days[s.weekday]} {clock(s.start_min)}–{clock(s.end_min)} {s.end_min>=1440&&'(+1)'} · {s.capacity}</p>)}
      <p>{t('Closed','बन्द')} · {item.blackouts.join(', ')||'—'}</p>
    </>}
    <h2>{t('Authorization references','अनुमति सन्दर्भ')}</h2>
    {Object.entries(item.evidence).map(([k,v])=><p key={k}>{t(...scopeLabels[k])} · {v}</p>)}
    {!item.independent&&<p>{t('A different reviewer is required.','अर्को समीक्षक आवश्यक छ।')}</p>}
    {item.independent&&item.state==='pending'&&<Action path={path} label={t('Publish','प्रकाशित गर्नुहोस्')} refresh
      values={v=>({version,decision:'published',checked:v.checked==='on'})}>
      <label><input type="checkbox" required name="checked"/> {t('I verified this content, consent and applicable prices.','मैले विवरण, अनुमति र लागू हुने मूल्य जाँचेको छु।')}</label>
    </Action>}
    {item.independent&&decisions[item.state]&&<Action path={path} label={t('Record decision','निर्णय राख्नुहोस्')} refresh values={v=>({...v,version})}>
      <label>{t('Return or restrict','फिर्ता वा सीमित गर्नुहोस्')}<select name="decision">
        {decisions[item.state].map(k=><option key={k} value={k}>{t(...states[k])}</option>)}
      </select></label>
      <Field name="note" label={t('Reason for provider','प्रदायकका लागि कारण')} maxLength={300}/>
    </Action>}
    {item.can_withdraw&&<Action path={'/publication-permissions/'+item.public_id+'/withdraw'} label={t('Record withdrawal','सहमति फिर्ता राख्नुहोस्')}
      values={()=>({version})} refresh confirm={t('Confirm authorized withdrawal?','अधिकृत सहमति फिर्ता पुष्टि गर्ने?')}/>}
  </details>
}

export default function ReviewQueue(){
  const {id}=useParams()
  const {t}=useAccount()
  const data=useResource('/reviews?community='+id)
  return <><h1>{t('Review queue','समीक्षा सूची')}</h1>
    <Status data={data}/>
    {data?.records?.length===0&&<p>{t('Nothing to review.','समीक्षा गर्न बाँकी छैन।')}</p>}
    {data?.records?.map(x=><Review item={x} key={x.public_id}/>)}
  </>
}
