import {useEffect,useRef,useState} from 'react'
import {useAccount} from '../services/auth'
import {nearest} from '../services/journey'

export default function LocationConsent({places,onSuggest,disabled}){
  const {t}=useAccount()
  const [state,set]=useState(()=>{
    try{return sessionStorage.getItem('sajha.manual')?'manual':'ask'}catch{return 'ask'}
  })
  const attempt=useRef(0)
  useEffect(()=>()=>{attempt.current++},[])
  function manual(){
    attempt.current++
    set('manual')
    try{sessionStorage.setItem('sajha.manual','1')}catch{/* Optional */}
  }
  function allow(){
    if(!navigator.geolocation||!window.isSecureContext){set('failed');return}
    const id=++attempt.current
    set('waiting')
    navigator.geolocation.getCurrentPosition(({coords})=>{
      if(id!==attempt.current)return
      const suggestion=nearest(places,coords)
      if(suggestion)onSuggest(suggestion.public_id)
      manual()
    },()=>{
      if(id!==attempt.current)return
      manual()
      set('failed')
    },{timeout:8000,maximumAge:0})
  }
  if(state==='manual')return <button className="text-link" type="button" disabled={disabled} onClick={()=>set('ask')}>{t('Use my location','मेरो स्थान प्रयोग गर्नुहोस्')}</button>
  return <section className="location-prompt">
    <div><strong>{t('Use your current location?','हालको स्थान प्रयोग गर्ने?')}</strong>
      <p>{t('Suggest the nearest listed starting point on this device. Your coordinates stay here and are discarded.','यस उपकरणमै नजिकको सुरुवाती स्थान सुझाव दिन्छ। तपाईंको स्थान बाहिर पठाइँदैन वा राखिँदैन।')}</p>
      {state==='failed'&&<p role="alert">{t('Location unavailable. Choose a place manually.','स्थान उपलब्ध छैन। आफैँ छान्नुहोस्।')}</p>}
    </div>
    <button className="secondary" disabled={disabled||state==='waiting'} onClick={allow}>{state==='waiting'?t('Locating…','खोज्दै…'):t('Allow location','स्थान अनुमति दिनुहोस्')}</button>
    <button className="text-link" onClick={manual}>{t('Choose manually','आफैँ छान्नुहोस्')}</button>
  </section>
}
