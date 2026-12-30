import {useState} from 'react'
import {useAccount} from '../services/auth'
import {access,clock,options} from '../services/marketplace'
import {fees,interests,minute,modes} from '../services/planner'

export default function PreferenceForm({initial,expenses,busy,submit}){
  const {t}=useAccount()
  const [p,set]=useState(initial)
  const [costs,setCosts]=useState(expenses||{transport:null,park:null,tax:null,other:0})
  function change(values){set({...p,...values})}
  const choose=(k,value)=>change({[k]:p[k].includes(value)?p[k].filter(v=>v!==value):[...p[k],value]})
  const check=(k,value,label)=><label key={value}><input type="checkbox" checked={p[k].includes(value)} onChange={()=>choose(k,value)}/> {label}</label>
  const amount=(value,update)=><input type="number" min="0" max="100000000" step=".01" placeholder={t('Unknown','अज्ञात')} defaultValue={value==null?'':value/100} onChange={e=>update(e.target.value===''?null:Math.round(Number(e.target.value)*100))}/>
  const time=(key,label)=><label>{label}<input required type="time" value={clock(p[key])} onChange={e=>change({[key]:minute(e.target.value)})}/></label>
  const stay=p.accommodation==='own'
  return <form className="plan-form" onSubmit={event=>{
    event.preventDefault()
    const values=Object.fromEntries(Object.keys(fees).filter(k=>k!=='lodging'||stay).map(k=>[k,costs[k]??null]))
    submit(p,values)
  }}>
    <fieldset disabled={busy}>
      <legend>{t('Trip details','यात्रा विवरण')}</legend>
      <div className="pref-grid">
        <label>{t('Departure · Nepal time','प्रस्थान · नेपाल समय')}<input type="datetime-local" required value={p.departure} onChange={e=>change({departure:e.target.value})}/></label>
        <label>{t('Days','दिन')}<select value={p.days} onChange={e=>change({days:+e.target.value,accommodation:e.target.value==='1'?'none':'community'})}>{[1,2,3].map(n=><option key={n}>{n}</option>)}</select></label>
        <label>{t('Travellers','यात्री')}<input type="number" min="1" max="50" required value={p.travellers} onChange={e=>change({travellers:e.target.value===''?'':+e.target.value})}/></label>
        <label>{t('Budget in NPR','बजेट रु')}<input type="number" min="0" max="100000000" step=".01" required defaultValue={initial.budget_paisa/100} onChange={e=>change({budget_paisa:Math.round(+e.target.value*100)})}/></label>
        <label>{t('Budget applies to','बजेटको आधार')}<select value={p.budget_basis} onChange={e=>change({budget_basis:e.target.value})}><option value="group">{t('Whole trip','पूरै यात्रा')}</option><option value="person">{t('Per person','प्रति व्यक्ति')}</option></select></label>
        <label>{t('Prioritize','प्राथमिकता')}<select value={p.mode} onChange={e=>change({mode:e.target.value})}>{options(modes,t).map(o=><option key={o.value} value={o.value}>{o.label}</option>)}</select></label>
        {p.days>1&&<label>{t('Accommodation','बास')}<select value={p.accommodation} onChange={e=>change({accommodation:e.target.value})}><option value="community">{t('Community homestay','सामुदायिक होमस्टे')}</option><option value="own">{t('Arranged independently','आफैँ मिलाएको')}</option></select></label>}
        {p.days>1&&!stay&&<label>{t('Rooms if known','थाहा भए कोठा सङ्ख्या')}<input type="number" min="1" max="50" defaultValue={p.rooms||''} placeholder={t('Use verified occupancy','प्रमाणित क्षमता')} onChange={e=>change({rooms:+e.target.value||null})}/></label>}
      </div>
    </fieldset>
    <fieldset disabled={busy}><legend>{t('What interests you?','तपाईंको रुचि')}</legend>
      <div className="tag-grid"><label><input type="checkbox" checked={!p.interests.length} onChange={()=>change({interests:[]})}/> {t('Open to anything','सबैमा रुचि')}</label>
        {Object.entries(interests).map(([k,v])=>check('interests',k,t(...v)))}</div>
      <details><summary>{t('Must-have experiences','अनिवार्य अनुभव')}</summary><div className="tag-grid">{Object.entries(interests).map(([k,v])=>check('required',k,t(...v)))}</div></details>
    </fieldset>
    <fieldset disabled={busy}><legend>{t('Additional trip costs','थप खर्च')}</legend>
      <p>{t('Enter group estimates in NPR. Use 0 only for included or inapplicable charges. Blank amounts stay unknown.','समूहको अनुमानित खर्च रुपैयाँमा। समावेश वा नलाग्ने भए मात्र ० राख्नुहोस्। खाली भए अज्ञात रहन्छ।')}</p>
      <div className="pref-grid">{Object.entries(fees).filter(([k])=>k!=='lodging'||stay).map(([k,v])=><label key={k}>{t(...v)}{amount(costs[k],x=>setCosts({...costs,[k]:x}))}</label>)}</div>
    </fieldset>
    <details><summary>{t('Travel hours, access and dietary needs','समय, पहुँच र भोजन')}</summary>
      <p>{p.transport==='car'?t('Car','कार'):t('Taxi','ट्याक्सी')} · {p.limit} {p.scope==='trip'?t('min extra for the trip','मिनेट पूरै यात्रामा'):t('min extra per stop','मिनेट प्रति बिसौनी')}</p>
      <div className="pref-grid">{time('window_start',t('Daily start','दैनिक सुरु'))}{time('window_end',t('Daily end','दैनिक अन्त्य'))}{time('latest',t('Latest arrival','अन्तिम आगमन'))}
        <label>{t('Dietary option','खाना विकल्प')}<input maxLength={80} value={p.diet} onChange={e=>change({diet:e.target.value,diet_required:!!e.target.value&&p.diet_required})}/></label></div>
      <label><input type="checkbox" disabled={!p.diet} checked={p.diet_required} onChange={()=>change({diet_required:!p.diet_required})}/> {t('Only meals with an exact confirmed dietary match','पुष्टि भएको मिल्दो खाना मात्र')}</label>
      {['access','prefer_access'].map(key=><fieldset key={key}><legend>{key==='access'?t('Required access','अनिवार्य पहुँच'):t('Preferred access','रुचाइएको पहुँच')}</legend>
        <div className="tag-grid">{Object.entries(access).slice(0,5).map(([k,v])=>check(key,k,t(...v)))}</div></fieldset>)}
    </details>
    <button className="primary" disabled={busy}>{busy?t('Checking schedules…','समय जाँच्दै…'):t('Generate itineraries','योजना बनाउनुहोस्')} →</button>
  </form>
}
