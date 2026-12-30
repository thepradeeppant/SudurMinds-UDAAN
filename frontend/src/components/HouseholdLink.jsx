import {useState} from 'react'
import {useAccount,useResource,api} from '../services/auth'
import {fields} from '../services/finance'
import {Field} from './Forms'
export default function HouseholdLink({community}){
 const {t}=useAccount()
 const [msg,set]=useState('')
 const data=useResource('/providers?community='+community)
 const providers=data?.providers?.filter(p=>p.household_access)
 if(!providers||providers.length<2)return null
 return <details><summary>{t('Link a shared household','साझा घरपरिवार जोड्नुहोस्')}</summary>
 <form onSubmit={async e=>{
  e.preventDefault()
  const {source,...v}=fields(e.currentTarget)
  try{
   const h=await api('/providers/'+source+'/household')
   if(!h.public_id||v.provider===source)throw new Error()
   await api('/households/'+h.public_id+'/links','POST',v)
   set(t('Linked for future completions','आगामी सेवाका लागि जोडियो'))
  }catch{set(t('Check consent and existing links.','सहमति र सम्बन्ध जाँच्नुहोस्।'))}
 }}>
 {['source','provider'].map(k=><label key={k}>{k==='source'?t('Provider with household','घरपरिवार भएको प्रदायक'):t('Provider to link','जोड्ने प्रदायक')}
 <select name={k}>{providers.map(p=><option key={p.public_id} value={p.public_id}>{p.display_name}</option>)}</select></label>)}
 <Field name="reference" label={t('Mutual consent reference','आपसी सहमति सन्दर्भ')}/>
 <button className="secondary">{t('Link household','जोड्नुहोस्')}</button><p role="status">{msg}</p></form></details>
}
