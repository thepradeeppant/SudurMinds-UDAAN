import {useState} from 'react'
import {useAccount} from '../services/auth'

export default function DownloadItinerary({data,disabled}){
  const {language,t}=useAccount()
  const [status,setStatus]=useState('')
  async function download(){
    setStatus('busy')
    try{
      const {itineraryPdf}=await import('../services/itineraryPdf')
      const bytes=await itineraryPdf(data,language)
      const url=URL.createObjectURL(new Blob([bytes],{type:'application/pdf'}))
      const link=document.createElement('a')
      link.href=url
      link.download='Sajha-Yatra-'+data.preferences.departure.slice(0,10)+'-'+language+'.pdf'
      document.body.append(link)
      link.click()
      link.remove()
      setTimeout(()=>URL.revokeObjectURL(url),60000)
      setStatus('')
    }catch{setStatus('error')}
  }
  return <div>
    <button className="secondary" type="button" disabled={disabled||status==='busy'} onClick={download}>
      <svg width="18" height="18" fill="none" stroke="currentColor" strokeWidth="1.8" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3v12m-5-5 5 5 5-5M4 15v6h16v-6"/></svg>
      {status==='busy'?t('Creating PDF…','PDF तयार हुँदैछ…'):t('Download PDF','PDF डाउनलोड गर्नुहोस्')}
    </button>
    {status==='error'&&<p role="alert">{t('PDF unavailable. Please try again.','PDF बनेन। फेरि प्रयास गर्नुहोस्।')}</p>}
  </div>
}
