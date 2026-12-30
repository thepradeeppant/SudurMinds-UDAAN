import {useState} from 'react'
import {useAccount} from '../services/auth'
import {clock,local,labels} from '../services/marketplace'
import {minute,money} from '../services/planner'

export default function ActivityEditor({data,item,day,apply,cancel}){
  const {t,language}=useAccount()
  const groups=data.preferences.selected.map((stop,i)=>({
    stop,
    name:data.stops?.[i]?local(data.stops[i],language).title:data.offers.find(o=>o.stop===stop)?.community,
    offers:data.offers.filter(o=>o.stop===stop)
  })).filter(group=>group.offers.length)
  const [stop,setStop]=useState(item?.stop||groups[0]?.stop)
  const offers=groups.find(group=>group.stop===stop)?.offers||[]
  const [id,select]=useState(item?.id||offers[0]?.id)
  const offer=offers.find(x=>x.id===id)
  const [when,move]=useState(day)
  const first=offer?.slots.find(x=>x.day===when)
  const [start,setStart]=useState(item?.start)
  const [q,setQ]=useState(item?.quantity)
  if(!offer)return <p role="alert">{t('No current offerings.','कुनै सेवा छैन।')} <button onClick={cancel}>{t('Close','बन्द')}</button></p>
  return <form className="activity-edit" onSubmit={e=>{
    e.preventDefault()
    apply({id,day:when,start:start??first.start,quantity:q??offer.default,locked:false})
  }}>
    {groups.length>1&&<label>{t('Community','समुदाय')}<select value={stop} onChange={e=>{
      const group=groups.find(g=>g.stop===e.target.value)
      setStop(group.stop)
      select(group.offers[0].id)
      setStart(null)
      setQ(null)
    }}>
      {groups.map(group=><option key={group.stop} value={group.stop}>{group.name}</option>)}
    </select></label>}
    <label>{t('Offering','सेवा')}<select value={id} onChange={e=>{select(e.target.value);setStart(null);setQ(null)}}>
      {offers.map(o=><option key={o.id} value={o.id}>{local(o,language).title} · {money(o.price)} / {t(...labels[o.unit])}</option>)}
    </select></label>
    <div className="pref-grid">
      <label>{t('Day','दिन')}<select value={when} onChange={e=>{move(+e.target.value);setStart(null)}}>
        {Array.from({length:data.preferences.days},(_,i)=><option key={i}>{i+1}</option>)}</select></label>
      <label>{t('Start time','सुरु समय')}<input type="time" required value={start==null?(first?clock(first.start):''):clock(start)} onChange={e=>setStart(e.target.value?minute(e.target.value):null)}/></label>
      {['product','stay'].includes(offer.category)&&offer.unit!=='person_night'&&<label>{offer.measure==='g'?t('Grams','ग्राम'):t(...labels[offer.unit])}<input type="number" required min={1} max={1000000} value={q??offer.default} onChange={e=>setQ(e.target.value===''?'':+e.target.value)}/></label>}
    </div>
    <p>{first?offer.slots.filter(x=>x.day===when).map(s=>clock(s.start)+'–'+clock(s.end)).join(', '):t('Closed on this day','यो दिन बन्द')}</p>
    <div className="flex flex-wrap gap-3">
      <button className="primary" disabled={!first}>{t('Apply changes','लागू गर्नुहोस्')}</button>
      <button className="text-link" type="button" onClick={cancel}>{t('Cancel','रद्द')}</button>
    </div>
  </form>
}
