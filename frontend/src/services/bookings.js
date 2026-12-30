import {useRef,useState} from 'react'
import {api,useAccount} from './auth'

export const states={
  submitted:['Submitted','पेश भयो'],under_review:['Under review','समीक्षामा'],
  awaiting_quote:['Awaiting quote','मूल्य प्रस्ताव बाँकी'],quoted:['Quote provided','मूल्य प्रस्ताव आयो'],
  revision_requested:['Revision requested','संशोधन अनुरोध'],expired:['Quote expired','प्रस्तावको म्याद सकियो'],
  awaiting_allocation:['Awaiting allocation','बाँडफाँट बाँकी'],declined:['Declined','अस्वीकृत'],cancelled:['Cancelled','रद्द भयो']
}
export const events={...states,comment:['Message','सन्देश'],accepted:['Quote accepted','प्रस्ताव स्वीकार भयो'],
  finance:['Payment update','भुक्तानी अपडेट'],
  held:['Temporary hold placed','अस्थायी रोक्का'],partially_held:['Partial hold placed','आंशिक रोक्का'],
  amended:['Request amended','अनुरोध संशोधन भयो'],clarify:['Clarification needed','स्पष्टीकरण आवश्यक'],decline:states.declined,
  revised:['Quote revised','प्रस्ताव संशोधन भयो'],rejected:['Quote rejected','प्रस्ताव अस्वीकार भयो'],
  requote:['New quote requested','नयाँ प्रस्ताव मागियो'],budget_updated:['Budget revised','बजेट संशोधन भयो'],
  superseded:['Replaced','बदलियो'],open:['Open','खुला']}
export const alternatives={similar:['Similar item at or below the known price','उही वा कम मूल्यमा समान वस्तु'],
  provider:['Another provider','अर्को प्रदायक'],time:['Another time within the window','सोही अवधिभित्र अर्को समय'],
  revised:['Another option with a revised quote','संशोधित प्रस्तावसहित अन्य विकल्प']}
export const groups={family:['Family','परिवार'],friends:['Friends','साथी'],education:['Education','शैक्षिक'],
  office:['Office','कार्यालय'],tour:['Tour','भ्रमण'],community:['Community','समुदाय']}
export const closed=p=>['declined','cancelled'].includes(p.status)
export const actionable=p=>['quoted','revision_requested','expired'].includes(p.status)
export const preview=draft=>api('/requests/preview','POST',{draft})
export const requestPath=id=>'/requests/'+id
export const inboxPath=id=>'/coordinator/requests/'+id

// Keep only random keys and digests across refreshes, never contact details or form contents.
export async function send(user,path,body,method='POST'){
  const bytes=new TextEncoder().encode(JSON.stringify([user,path,body,method]))
  const digest=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes))).join('.')
  const slot='sy-request-'+digest
  const key=sessionStorage.getItem(slot)||crypto.randomUUID()
  sessionStorage.setItem(slot,key)
  const result=await api(path,method,{...body,key})
  sessionStorage.removeItem(slot)
  return result
}

export function useOperation(){
  const {user,t,update}=useAccount()
  const [busy,set]=useState(false)
  const lock=useRef(false)
  const [error,fail]=useState('')
  async function run(action){
    if(lock.current)return
    lock.current=true
    set(true)
    fail('')
    try{await action()}catch(e){
      fail(e.status===409?t('The request, availability or terms changed. Reopen and review before continuing.','अनुरोध, उपलब्धता वा सर्त फेरिएको छ। फेरि खोलेर जाँच्नुहोस्।'):
        e.status===400?t('Check quantities, time windows, prices and permitted alternatives.','परिमाण, समय, मूल्य र विकल्प जाँच्नुहोस्।'):
        e.status===403||e.status===404?t('This request is unavailable to your account.','यो अनुरोध तपाईंको खातामा उपलब्ध छैन।'):
        t('Unable to verify the result. Check My requests or retry the same action.','नतिजा खुलेन। मेरा अनुरोध हेर्नुहोस् वा फेरि प्रयास गर्नुहोस्।'))
    }finally{lock.current=false;set(false)}
  }
  function act(path,data,done){
    return run(async()=>{
      const result=await send(user.public_id,path,data)
      if(done)done(result)
      await update()
    })
  }
  return {busy,error,run,act}
}
