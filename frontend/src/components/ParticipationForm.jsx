import {useState} from 'react'
import {useAccount,useResource} from '../services/auth'
import {Action,Status} from './Forms'

export default function ParticipationForm({id}){
  const {t}=useAccount()
  const path='/providers/'+id+'/participation'
  const [updated,set]=useState(null)
  const data=useResource(path)
  if(!data||data.failed)return <Status data={data}/>
  const {version,enabled,pauses}=updated?.version>data.version?updated:data
  return <section className="rq-box">
    <h3>{t('Collective participation','सामूहिक सहभागिता')}</h3>
    <p>{enabled?t('Opted in','सहभागी'):t('Opted out','सहभागी छैन')} · {t('Pausing keeps your place in rotation. Affected holds may be released.','रोक्दा पालो सुरक्षित रहन्छ। सम्बन्धित रोक्का फुकुवा हुन सक्छ।')}</p>
    <Action path={path} method="PATCH" label={enabled?t('Opt out','छोड्नुहोस्'):t('Opt in','सहभागी हुनुहोस्')} done={set}
      confirm={t('Change participation with provider permission?','प्रदायकको सहमतिमा सहभागिता बदल्ने?')} values={()=>({version,enabled:!enabled})}/>
    {pauses.map((p,i)=><p key={i}>{p.start_day} – {p.end_day||t('Until resumed','फेरि सुरु नभएसम्म')}</p>)}
    {!!pauses.length&&<Action path={path+'/resume'} label={t('Resume all dates','सबै दिन सुरु गर्नुहोस्')} done={set} values={()=>({version})}/>}
    {!!enabled&&<Action path={path+'/pause'} label={t('Pause participation','सहभागिता रोक्नुहोस्')} done={set} values={v=>({...v,version})}>
      <label>{t('From (default today in Nepal)','सुरु (नेपालमा आज)')}<input type="date" name="start"/></label>
      <label>{t('Through (optional)','अन्तिम दिन (वैकल्पिक)')}<input type="date" name="end"/></label>
    </Action>}
  </section>
}
