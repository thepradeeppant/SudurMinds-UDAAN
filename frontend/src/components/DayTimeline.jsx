import {useState} from 'react'
import {useAccount} from '../services/auth'
import {clock,local,labels} from '../services/marketplace'
import {entries,money,time,names} from '../services/planner'
import ActivityEditor from './ActivityEditor'
import PlanConflicts from './PlanConflicts'

export default function DayTimeline({data,day,update}){
  const {t,language}=useAccount()
  const [editing,edit]=useState(null)
  const items=entries(data.plan)
  function apply(i,entry){
    const next=items.slice()
    next[i]=entry
    update(next)
    edit(null)
  }
  const close=()=>edit(null)
  const today=data.plan.items.filter(item=>item.day===day)
  return <section className="day-line">
    <div className="day-price">{t('Day','दिन')} {day} · {t('Activities & stays','गतिविधि र बास')}
      <b>{money(today.reduce((sum,x)=>sum+x.cost,0))}</b>
    </div>
    {data.plan.items.map((item,i)=>{
      if(item.day!==day)return null
      const name=local(item,language)
      const stop=data.stops?.[data.preferences.selected.indexOf(item.stop)]
      const amount=item.unit==='kg'||item.unit==='100g'?item.quantity+' g':item.quantity+' × '+money(item.price)
      return <article key={i} className="event">
        <p className="movement">
          {item.travel>0&&<>{item.travel} {t('min drive','मिनेट सवारी')} · </>}
          {item.buffer} {item.category==='stay'?t('min check-in','मिनेट चेक-इन'):t('min transition','मिनेट तयारी')}
          {item.wait>0&&<> · {item.wait} {t('min wait','मिनेट प्रतीक्षा')}</>}
        </p>
        <div className="event-body">
          <span className="event-time">{clock(item.start)} – {time(item.end)}</span>
          <div className="line-title"><h3 lang={name.lang}>{name.title}</h3><strong>{money(item.cost)}</strong></div>
          <p>{stop?local(stop,language).title:item.community} · {t(...names[item.beneficiary])}</p>
          <p>{amount}{['kg','100g'].includes(item.unit)&&' · '+money(item.price)} / {t(...labels[item.unit])}</p>
          {item.category==='stay'&&<p>{t('Includes 30 min for checkout','चेकआउटका लागि ३० मिनेटसहित')}</p>}
          {item.excludes&&<p>{t('Excludes','बाहेक')} · {item.excludes}</p>}
          <PlanConflicts issues={item.issues}/>
          <div className="row-buttons">
            <button type="button" aria-pressed={item.locked} onClick={()=>apply(i,{...items[i],locked:!item.locked})}>{item.locked?t('Unlock','खोल्नुहोस्'):t('Lock','ताल्चा')}</button>
            {!item.locked&&<>
              <button type="button" onClick={()=>edit(i)}>{t('Edit or replace','सम्पादन वा बदल्नुहोस्')}</button>
              <button type="button" onClick={()=>{close();update(items.filter((_,j)=>i!==j))}}>{t('Remove','हटाउनुहोस्')}</button>
            </>}
          </div>
          {editing===i&&<ActivityEditor {...{data,item,day}} apply={v=>apply(i,v)} cancel={close}/>}
        </div>
      </article>
    })}
    {editing===items.length?<ActivityEditor data={data} day={day} apply={v=>apply(items.length,v)} cancel={close}/>:
      <button className="secondary" onClick={()=>edit(items.length)}>＋ {t('Add activity','गतिविधि थप्नुहोस्')}</button>}
    {day===data.preferences.days&&data.plan.final_leg!==null&&<p className="movement">{data.plan.final_leg} {t('min drive to destination','मिनेट गन्तव्यसम्म')}</p>}
  </section>
}
