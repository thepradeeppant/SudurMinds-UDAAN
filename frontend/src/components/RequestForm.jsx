import {useState} from 'react'
import {Link,useNavigate} from 'react-router'
import {useAccount} from '../services/auth'
import {preview,groups,requestPath,useOperation} from '../services/bookings'
import {money} from '../services/planner'
import {paisa} from '../services/marketplace'
import RequestItems from './RequestItems'
import PickupPreferences,{WindowFields,PickupFields} from './PickupPreferences'
import RequestSummary,{Total} from './RequestSummary'
import {RequestNotice} from './RequestStatus'

function Group({data,set,options,amend}){
  const {t}=useAccount()
  return <>
    <label>{t('Community','समुदाय')}<select required disabled={amend} value={data.community||''} onChange={e=>set({community:e.target.value,pickup:''})}>
      <option value="">{t('Choose a community','समुदाय छान्नुहोस्')}</option>
      {options.communities.map(c=><option key={c.id} value={c.id}>{c.title}</option>)}
    </select></label>
    {!options.communities.length&&<p role="status">{t('No published communities yet.','प्रकाशित समुदाय छैन।')}</p>}
    <div className="rq-grid">
      <label>{t('Group name (optional)','समूहको नाम (वैकल्पिक)')}<input maxLength={80} value={data.group_name||''} onChange={e=>set({group_name:e.target.value})}/></label>
      <label>{t('Type (optional)','प्रकार (वैकल्पिक)')}<select value={data.group_type||''} onChange={e=>set({group_type:e.target.value})}>
        <option value="">—</option>{Object.entries(groups).map(([k,v])=><option value={k} key={k}>{t(...v)}</option>)}</select></label>
      <label>{t('Travellers','यात्री')}<input type="number" min="1" max="50" required value={data.guests||''} onChange={e=>set({guests:Number(e.target.value)})}/></label>
      <label>{t('Service date','सेवा मिति')}<input type="date" value={data.date||''} required onChange={e=>set({date:e.target.value})}/></label>
    </div>
    <fieldset><legend>{t('Preferred time in Nepal','इच्छाइएको समय (नेपाल)')}</legend><WindowFields data={data} set={set}/></fieldset>
    <div className="rq-grid">
      <label>{t('Budget (NPR)','बजेट (रु.)')}<input type="number" min="0" max="100000000" required step="0.01" value={data.budget==null?'':data.budget/100} onChange={e=>set({budget:e.target.value===''?null:paisa(e.target.value)})}/></label>
      <label>{t('Budget basis','बजेटको आधार')}<select value={data.basis} onChange={e=>set({basis:e.target.value})}><option value="group">{t('Whole group','पूरै समूह')}</option><option value="person">{t('Per person','प्रति व्यक्ति')}</option></select></label>
    </div>
  </>
}
export default function RequestForm({initial,options,request,source}){
  const {t}=useAccount()
  const navigate=useNavigate()
  const [data,replace]=useState(initial)
  const [review,show]=useState(null)
  const group=data.kind==='group'
  const [step,go]=useState(group?0:2)
  const {busy,error,run,act}=useOperation()
  const steps=[t('Group','समूह'),t('Requirements','आवश्यकता'),t('Preferences','प्राथमिकता'),t('Review','समीक्षा')]
  const set=patch=>replace({...data,...patch})
  const points=options?.communities.find(c=>c.id===data.community)?.points||{}
  const path=request?requestPath(request.id)+'/amend':'/requests'
  const needsPickup=group&&data.items.some(x=>x.category==='product')
  function next(e){
    e.preventDefault()
    if(step<2)return go(step+1)
    if(step===2)return run(async()=>{show(await preview(data));go(3)})
    act(path,{draft:data,review:review.review,version:request?.version,ack:true},r=>navigate(requestPath(r.request_id),{replace:true}))
  }
  return <div className="rq">
    <p className="eyebrow">{t('Draft','मस्यौदा')} · {request?.reference||t('Unsent','पठाइएको छैन')}</p>
    <h1>{request?t('Amend request','अनुरोध संशोधन'):group?t('Group request','समूह अनुरोध'):t('Booking review','बुकिङ समीक्षा')}</h1>
    {group&&<ol className="rq-steps">{steps.map((name,i)=><li key={name} aria-current={i===step?'step':undefined}>{i+1} · {name}</li>)}</ol>}
    <form onSubmit={next} key={step}>
      {step===0&&<>
        {!request&&options.sample&&<button className="secondary" type="button" onClick={()=>replace(options.sample)}>{t('Use fictional group of 20','२० जनाको नमुना प्रयोग गर्नुहोस्')}</button>}
        <Group {...{data,set,options}} amend={!!request}/>
      </>}
      {step===1&&<RequestItems items={data.items} change={items=>set({items,split_stay:!!data.split_stay&&items.some(x=>x.category==='stay')})}/>}
      {step===2&&group&&data.items.some(x=>x.category==='stay')&&<label><input type="checkbox" checked={!!data.split_stay} onChange={e=>set({split_stay:e.target.checked})}/> {t('Allow stays across multiple hosts','धेरै घरमा बाँडिएर बस्न अनुमति')}</label>}
      {step===2&&(group?<>{needsPickup&&<PickupFields {...{points,data,set}}/>}<PickupPreferences data={data} set={set}/></>:<>
        <Link className="text-link" to={'/itineraries/'+initial.itinerary}>{t('Edit saved itinerary','योजना सच्याउनुहोस्')}</Link>
        {source.parts.map(p=>{
          const key=p.community_key
          const pref=data.preferences?.[key]||{}
          return <fieldset className="rq-box" key={key}><legend>{p.community}</legend>
            <p>{p.items.map(x=>x.title).join(' · ')}</p>
            {!p.ready&&<p role="alert">{t('No available coordinator. Exclude this stop or wait.','संयोजक उपलब्ध छैन। यो स्थान हटाउनुहोस् वा पर्खनुहोस्।')}</p>}
            {!request&&source.parts.length>1&&<label><input type="checkbox" checked={data.exclude?.includes(key)||false} onChange={e=>set({exclude:e.target.checked?[...(data.exclude||[]),key]:data.exclude.filter(x=>x!==key)})}/> {t('Exclude this community','यो समुदाय हटाउनुहोस्')}</label>}
            {!data.exclude?.includes(key)&&<PickupPreferences data={pref} set={v=>set({preferences:{...data.preferences,[key]:{...pref,...v}}})}/>}
          </fieldset>
        })}
      </>)}
      {step===3&&<>
        {review.parts.map(p=><section className="rq-box" key={p.community_key}>
          <h2>{p.community} · {t('Coordinator inbox','संयोजकको इनबक्स')}</h2>
          {!p.ready&&<p role="alert">{t('No available coordinator. Submission blocked.','संयोजक उपलब्ध छैन। पठाउन मिल्दैन।')}</p>}
          <RequestSummary part={p}/>
        </section>)}
        {review.excluded.map((x,i)=><small key={i}>{t('Excluded','समावेश छैन')} · {x.title} · {money(x.cost)}</small>)}
        <div>{t('Private budget','निजी बजेट')} · {money(review.budget)}</div>
        <Total amount={review.total} guests={review.parts[0].terms.guests} estimate={group}/>
        {group&&<strong>{t('A coordinator must quote this request. Capacity is unverified.','संयोजकले मूल्य पठाउनुपर्छ। क्षमता जाँच बाँकी छ।')}</strong>}
        <RequestNotice/>
        <label><input type="checkbox" required/> {t('I reviewed the recipients, quantities, prices and terms.','मैले प्राप्तकर्ता, परिमाण, मूल्य र सर्त जाँचें।')}</label>
      </>}
      {error&&<p role="alert">{error}</p>}
      <div className="row">
        {step>(group?0:2)&&<button className="secondary" disabled={busy} type="button" onClick={()=>go(step-1)}>{t('Back','पछाडि')}</button>}
        <button disabled={busy||(step===3&&review.parts.some(p=>!p.ready))} className="primary">{step<2?t('Next','अर्को'):step===2?t('Review request','अनुरोध जाँच्नुहोस्'):request?t('Send amendment','संशोधन पठाउनुहोस्'):t('Submit request','अनुरोध पठाउनुहोस्')}</button>
      </div>
    </form>
  </div>
}
