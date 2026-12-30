import LocationConsent from './LocationConsent'
import {useAccount} from '../services/auth'
import PlaceSearch from './PlaceSearch'

export default function RouteForm({form,places,change,submit,reset,busy,disabled,preview=false}){
  const {t}=useAccount()
  const place=(key,label)=><PlaceSearch name={key} label={label} places={places}
    value={form[key]} choose={value=>change({[key]:value})}/>
  return <form className="journey-form" onSubmit={e=>{e.preventDefault();submit()}}>
    <fieldset disabled={disabled} className="journey-fields">
      {place('origin',t('From','देखि'))}
      <button className="swap" type="button" disabled={!form.origin||!form.destination} onClick={()=>change({origin:form.destination,destination:form.origin})} aria-label={t('Swap places','स्थान साट्नुहोस्')}>⇄</button>
      {place('destination',t('To','सम्म'))}
      <label>{t('Departure · Nepal time','प्रस्थान · नेपाल समय')}<input required type="datetime-local" value={form.departure} onChange={e=>change({departure:e.target.value})}/></label>
    </fieldset>
    <div className="route-actions">
      <LocationConsent places={places} disabled={busy} onSuggest={origin=>change({origin})}/>
      <div className="route-submit">
        <button type="button" onClick={reset} className="text-link">{t('Reset','हटाउनुहोस्')}</button>
        <button className="primary" disabled={busy}>{busy?t('Searching…','खोज्दै…'):preview?t('Show route','मार्ग देखाउनुहोस्'):t('Find stops','बिसौनी खोज्नुहोस्')} →</button>
      </div>
    </div>
    <details className="travel-options" onInvalidCapture={event=>{event.currentTarget.open=true}}>
      <summary>
        <strong>{t('Travel options','यात्राका विकल्प')}</strong>
        <span>{form.transport==='car'?t('Car','कार'):t('Taxi','ट्याक्सी')}
          {!preview&&<> · {form.limit} {form.scope==='trip'?t('min extra per trip','मिनेट थप प्रति यात्रा'):t('min extra per stop','मिनेट थप प्रति बिसौनी')}</>}
          {!preview&&form.include_unavailable&&t(' · All stops',' · सबै बिसौनी')}
        </span>
      </summary>
    <fieldset disabled={disabled} className="route-budget">
      <label>{t('Travel by','सवारी')}<select value={form.transport} onChange={e=>change({transport:e.target.value})}><option value="car">{t('Car','कार')}</option><option value="taxi">{t('Taxi','ट्याक्सी')}</option></select></label>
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
    </fieldset>
    </details>
  </form>
}
