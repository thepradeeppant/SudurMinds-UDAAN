import {useState} from 'react'
import {useAccount,useResource} from '../services/auth'
import {useTasks} from '../services/workflows'
import ImportReport from '../components/ImportReport'
import {Field} from '../components/Forms'
import FinancialStatus from '../components/FinancialStatus'
import {csvHeader} from '../services/pilotImports'
export default function PilotImports(){
 const {user,t}=useAccount()
 const places=user.memberships.filter(m=>m.role==='coordinator'&&m.status==='active')
 const [community,choose]=useState(places[0]?.community)
 const data=useResource('/providers?community='+community)
 const op=useTasks('/pilot-imports')
 const [files,keep]=useState({})
 const [error,fail]=useState(false)
 return <div className="wf rq fin"><h1>{t('Pilot import review','आयात समीक्षा')}</h1>
 <FinancialStatus op={op}/>
 <p className="fin-demo">{t('Fictional records only. Keep this tab open through review. Preview expires in 15 minutes.','नमुना मात्रै। समीक्षा नसकिँदासम्म खुला राख्नुहोस्। पूर्वावलोकन १५ मिनेटका लागि हो।')}</p>
 <a className="text-link" download="pilot.csv" href={'data:text/csv;charset=utf-8,'+encodeURIComponent(csvHeader+'\n')}>{t('CSV template','CSV ढाँचा')}</a>
 <form onSubmit={async e=>{
  e.preventDefault()
  const f=new FormData(e.currentTarget)
  fail(false)
  try{
   if(f.get('file').size>120000)throw new Error()
   const payload={provider:f.get('provider'),origin:'fictional',source:f.get('source'),csv:await f.get('file').text(),extra:JSON.parse(f.get('extra')||'{}')}
   op.act('/pilot-imports/preview',payload,r=>keep(v=>({...v,[r.id]:payload})),'POST',true)
  }catch{fail(true)}
 }}>
 <label>{t('Community','समुदाय')}<select value={community} onChange={e=>choose(e.target.value)}>{places.map(m=><option key={m.community} value={m.community}>{m.name_en}</option>)}</select></label>
 <label>{t('Authorized provider','अधिकृत प्रदायक')}<select name="provider" required><option value="">—</option>{data?.providers?.filter(p=>p.import_access).map(x=><option value={x.public_id} key={x.public_id}>{x.display_name}</option>)}</select></label>
 <Field label={t('Source','स्रोत')} name="source"/><Field type="file" name="file" accept=".csv" label="CSV · 120 KB"/>
 <label>{t('Optional schedule, stock or profile JSON','वैकल्पिक तालिका, मौज्दात वा परिचय JSON')}<textarea name="extra" placeholder='{"stock":{"bag":5}}'/></label>
 <button disabled={op.busy} className="primary">{t('Review file','फाइल जाँच')}</button>
 {error&&<p role="alert">{t('Check size and JSON.','आकार र JSON जाँच्नुहोस्।')}</p>}</form>
 {op.data?.batches?.map(r=><ImportReport key={r.id} op={op} record={r} payload={files[r.id]}/>)}
 </div>
}
