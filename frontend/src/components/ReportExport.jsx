import {useState} from 'react'
import {useAccount} from '../services/auth'
import {download} from '../services/reportExports'
import {money} from '../services/planner'
export default function ReportExport({op,query}){
 const {t}=useAccount()
 const [r,set]=useState()
 function run(format){
  op.act('/reports/export?'+query,{format},v=>{set(v);if(v.csv&&format==='csv')download(v.csv);if(v.csv&&format==='print')setTimeout(()=>window.print(),100)},'POST',true)
 }
 return <div className="row">
 <button disabled={op.busy} className="secondary" onClick={()=>run('csv')}>{t('Redacted CSV','सुरक्षित CSV')}</button>
 <button disabled={op.busy} className="text-link" onClick={()=>run('print')}>{t('Print summary','सारांश छाप्नुहोस्')}</button>
 {r?.suppressed&&<p role="status">{t('Insufficient data for a privacy-safe breakdown.','गोपनीयताका लागि पर्याप्त विवरण छैन।')}</p>}
 {r?.csv&&<section className="fin-print"><h2>Sajha Yatra · {r.origin}</h2>{r.from} – {r.to}<p>{t('Recorded revenue','आम्दानी')} · {money(r.revenue)}</p>{t('Contributors','प्रदायक')} · {r.contributors}</section>}
 </div>
}
