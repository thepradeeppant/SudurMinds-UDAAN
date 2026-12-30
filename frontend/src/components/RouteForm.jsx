import {useAccount} from '../services/auth'
import {districts} from '../services/districts'

export default function RouteForm({form,places,change,submit,reset,busy,disabled,preview=false}){
  const {t,language}=useAccount()
  const place=(key,label)=><label>{label}<select required value={form[key]} onChange={e=>change({[key]:e.target.value})}>
    <option value="">{t('Choose a public place','सार्वजनिक स्थान छान्नुहोस्')}</option>
    {places.map(p=>{
      const district=t(p.district,districts[p.district]||p.district)
      const area=p.municipality==='Demo'||p.source_ref?district:p.municipality+', '+district
      return <option key={p.public_id} value={p.public_id}>{p['name_'+language]} · {area}</option>
    })}
  </select></label>
  return <form className="journey-form" onSubmit={e=>{e.preventDefault();submit()}}>
    <fieldset disabled={disabled} className="journey-fields">
      {place('origin',t('From','देखि'))}
      <button className="swap" type="button" onClick={()=>change({origin:form.destination,destination:form.origin})} aria-label={t('Swap places','स्थान साट्नुहोस्')}>⇄</button>
      {place('destination',t('To','सम्म'))}
      <label>{t('Departure · Nepal time','प्रस्थान · नेपाल समय')}<input required type="datetime-local" value={form.departure} onChange={e=>change({departure:e.target.value})}/></label>
      <label>{t('Travel by','सवारी')}<select value={form.transport} onChange={e=>change({transport:e.target.value})}><option value="car">{t('Car','कार')}</option><option value="taxi">{t('Taxi','ट्याक्सी')}</option></select></label>
    </fieldset>
    <fieldset disabled={disabled} className="route-budget">
      {!preview&&<>
      <div><strong>{t('Maximum extra driving','अधिकतम अतिरिक्त यात्रा')}</strong>
        <div className="limit-row">{[10,20,30,45,60].map(n=><button type="button" key={n} aria-pressed={n===form.limit} onClick={()=>change({limit:n})}>{n}</button>)}
          <label><input type="number" min={0} max={180} required value={form.limit} aria-label={t('Custom detour in minutes','अतिरिक्त मिनेट')} onChange={e=>change({limit:e.target.value===''?'':Number(e.target.value)})}/>{t('min','मिनेट')}</label>
        </div>
      </div>
      <div className="route-checks">
        <div>{['trip','stop'].map(k=><label key={k}><input type="radio" name="scope" checked={form.scope===k} onChange={()=>change({scope:k})}/> {k==='trip'?t('Entire journey','पूरै यात्रा'):t('Per stop','प्रति बिसौनी')}</label>)}</div>
        <label><input type="checkbox" checked={form.include_unavailable} onChange={e=>change({include_unavailable:e.target.checked})}/> {t('Include unavailable stops','अनुपलब्ध स्थान पनि देखाउनुहोस्')}</label>
      </div>
      </>}
      <div className="flex items-center gap-4 flex-wrap">
        <button type="button" onClick={reset} className="text-link">{t('Reset','हटाउनुहोस्')}</button>
        <button className="primary" disabled={busy}>{busy?t('Searching…','खोज्दै…'):preview?t('Show route','मार्ग देखाउनुहोस्'):t('Find stops','बिसौनी खोज्नुहोस्')} →</button>
      </div>
    </fieldset>
  </form>
}
