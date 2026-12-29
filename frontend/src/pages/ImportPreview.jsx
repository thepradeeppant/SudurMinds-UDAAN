import {useState} from 'react'
import {useParams} from 'react-router'
import {useAccount,api} from '../services/auth'
import {Field,Action} from '../components/Forms'
import {money} from '../services/marketplace'
const header='external_id,title,description,language,category,unit,npr,free,capacity,minimum,duration,notice,preparation,rooms,beds,point,instructions,verified_on,consent'
export default function ImportPreview(){
  const {t}=useAccount()
  const {id}=useParams()
  const [result,set]=useState(null)
  const [busy,lock]=useState(false)
  async function preview(event){
    event.preventDefault()
    const form=new FormData(event.currentTarget)
    const file=form.get('file')
    lock(true)
    set(null)
    try{
      if(file.size>120000)throw new Error()
      const data={provider:id,csv:await file.text(),source:form.get('source')}
      const r=await api('/imports/preview','POST',data)
      set({...r,data})
    }catch{set({failed:true})}finally{lock(false)}
  }
  return <>
    <h1>{t('CSV preview','CSV पूर्वावलोकन')}</h1>
    <p>{t('Fictional demo records only. UTF-8, up to 100 rows and 120 KB. Use ISO dates and yes or no for free. Consent must be granted or pending.','काल्पनिक नमुना मात्र। UTF-8, बढीमा १०० पङ्क्ति र १२० KB। ISO मिति, free मा yes वा no तथा consent मा granted वा pending राख्नुहोस्।')}</p>
    <a className="text-link" download="listings.csv" href={'data:text/csv;charset=utf-8,'+encodeURIComponent(header+'\n')}>{t('Download CSV header','CSV शीर्षक डाउनलोड गर्नुहोस्')}</a>
    <form onSubmit={preview} onChange={()=>set(null)}>
      <Field name="source" label={t('Source reference','स्रोत सन्दर्भ')} disabled={busy}/>
      <label>{t('CSV file','CSV फाइल')}<input name="file" required type="file" accept=".csv" disabled={busy}/></label>
      <button className="primary" disabled={busy}>{t('Preview','पूर्वावलोकन')}</button>
    </form>
    {result?.failed&&<p role="alert">{t('Check demo access, CSV headers and file size.','नमुना पहुँच, CSV शीर्षक र आकार जाँच्नुहोस्।')}</p>}
    {result?.data&&<h2>{result.data.source}</h2>}
    {result?.rows?.map(r=><p key={r.row}>{t('Row','पङ्क्ति')} {r.row} · {r.error?
      <strong>{t('Correct field or duplicate','विवरण वा दोहोरो प्रविष्टि सच्याउनुहोस्')} · {r.error}</strong>:
      [r.external_id,r.offer.content.title,money(r.offer,t),r.verified_on,r.consent].join(' · ')}</p>)}
    {result?.ticket&&<Action path="/imports/confirm" values={()=>({...result.data,ticket:result.ticket})} label={t('Create drafts','मस्यौदा बनाउनुहोस्')}
      confirm={t('Import these fictional rows?','यी नमुना पङ्क्ति ल्याउने?')} done={r=>set(r)}/>}
    {result?.drafts&&<p role="status">{t('Drafts created','मस्यौदा बनाइयो')} · {result.drafts}</p>}
  </>
}
