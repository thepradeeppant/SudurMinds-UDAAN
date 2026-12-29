import {useState} from 'react'
import {useAccount} from '../services/auth'
import {Action,Field} from './Forms'
const clock=n=>[Math.floor(n/60)%24,n%60].map(x=>String(x).padStart(2,'0')).join(':')
const minutes=s=>Number(s.slice(0,2))*60+Number(s.slice(3))
export default function AvailabilityForm({item}){
  const {t,language}=useAccount()
  const path='/listings/'+item.public_id
  const [weekly,setWeekly]=useState(false)
  const version=item.version
  const days=Array.from({length:7},(_,i)=>new Intl.DateTimeFormat(language==='ne'?'ne-NP':'en',{weekday:'long',timeZone:'UTC'}).format(Date.UTC(2025,0,6+i)))
  function add(v){
    const start=minutes(v.start),end=minutes(v.end)
    const slot={first_day:v.first,last_day:weekly?v.last:v.first,weekday:weekly?Number(v.weekday):null,
      start_min:start,end_min:end+(end<=start?1440:0),capacity:Number(v.capacity),resource:v.resource}
    return {version,slots:[...item.slots,slot],blackouts:item.blackouts}
  }
  const remove=(key,index)=><Action path={path+'/availability'} method="PUT" refresh label={t('Remove','हटाउनुहोस्')}
    values={()=>({version,slots:item.slots,blackouts:item.blackouts,[key]:item[key].filter((_,i)=>i!==index)})}/>
  return <details>
    <summary>{t('Availability and stock','उपलब्धता र मौज्दात')}</summary>
    {item.category==='product'&&<Action path={path+'/inventory'} method="PUT" refresh label={t('Update stock','मौज्दात अद्यावधिक गर्नुहोस्')} values={v=>({version,quantity:Number(v.quantity)})}>
      <Field name="quantity" label={item.measure==='g'?t('Grams in stock','मौज्दात ग्राम'):t('Units in stock','मौज्दात एकाइ')} type="number" min={0} defaultValue={item.quantity}/>
    </Action>}
    <h3>{t('Nepal time','नेपालको समय')}</h3>
    {item.slots.map((s,i)=><div className="row" key={i}>
      {s.resource} · {s.first_day} {s.weekday!==null&&'– '+s.last_day+' · '+days[s.weekday]} · {clock(s.start_min)}–{clock(s.end_min)} {s.end_min>=1440&&'(+1)'} · {s.capacity}
      {remove('slots',i)}
    </div>)}
    <p>{t('Use the same resource name for shared spaces or staff. An end time at or before the start means the following day.','साझा ठाउँ वा व्यक्तिलाई एउटै नाम दिनुहोस्। अन्तिम समय सुरु समयभन्दा अघि वा समान भए अर्को दिन मानिन्छ।')}</p>
    <Action path={path+'/availability'} method="PUT" values={add} label={t('Add time slot','समय थप्नुहोस्')} refresh>
      <Field name="resource" label={t('Resource name (private)','स्रोतको नाम (निजी)')} maxLength={60}/>
      <Field name="first" type="date" label={t('Start date','सुरु मिति')}/>
      <label><input type="checkbox" checked={weekly} onChange={e=>setWeekly(e.target.checked)}/> {t('Repeat weekly','साप्ताहिक दोहोर्‍याउनुहोस्')}</label>
      {weekly&&<>
        <Field name="last" type="date" label={t('Last date (within a year)','अन्तिम मिति (एक वर्षभित्र)')}/>
        <label>{t('Weekday','बार')}<select name="weekday">{days.map((d,i)=><option value={i} key={d}>{d}</option>)}</select></label>
      </>}
      <Field name="start" type="time" label={t('Start time','सुरु समय')}/>
      <Field name="end" type="time" label={t('End time','अन्तिम समय')}/>
      <Field type="number" name="capacity" min={item.minimum} max={item.capacity} defaultValue={item.capacity} label={t('Slot capacity','समयको क्षमता')}/>
    </Action>
    {item.blackouts.map((d,i)=><div key={d} className="row">{d} {remove('blackouts',i)}</div>)}
    <Action path={path+'/availability'} method="PUT" refresh label={t('Close date','मिति बन्द गर्नुहोस्')}
      values={v=>({version,slots:item.slots,blackouts:[...item.blackouts,v.day]})}>
      <Field name="day" type="date" label={t('Blackout date','बन्द मिति')}/>
    </Action>
  </details>
}
