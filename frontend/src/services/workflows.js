import {useEffect,useState,useRef} from 'react'
import {api,useAccount} from './auth'
import {send} from './bookings'

export const labels={
  responses:['Awaiting providers','प्रदायकको जवाफ बाँकी'],assigned:['Work assigned','काम बाँडियो'],offered:['New assignment','नयाँ जिम्मेवारी'],
  accepted:['Accepted','स्वीकार भयो'],declined:['Declined','अस्वीकृत'],released:['Released','फुकुवा'],withdrawn:['Provider withdrew','प्रदायकले छोडे'],
  timeout:['Response overdue','जवाफ ढिलो'],replacement:['Replacement needed','विकल्प आवश्यक'],reallocate:['Reallocation needed','फेरि बाँड्नुहोस्'],
  shortage:['Shortage','आपूर्ति अपुग'],verification:['Ready to verify','प्रमाणित गर्न तयार'],verified:['Verified','प्रमाणित'],
  consent:['Final consent needed','अन्तिम सहमति आवश्यक'],confirmed:['Confirmed','पुष्टि भयो'],reconfirm:['Reconfirm visit','पुनः पुष्टि गर्नुहोस्'],
  reminder:['Visit reminder','भ्रमण सम्झना'],reconfirmed:['Visit reconfirmed','भ्रमण पुनः पुष्टि भयो'],ready:['Ready for pickup','सङ्कलनका लागि तयार'],
  progress:['In progress','चालु'],partial:['Partially completed','आंशिक सम्पन्न'],delivered:['Awaiting receipt','प्राप्ति पुष्टि बाँकी'],
  received:['Receipt verified','प्राप्ति पुष्टि भयो'],picked_up:['Collected','सङ्कलन भयो'],completed:['Completed','सम्पन्न'],
  expired:['Expired','म्याद सकियो'],cancelled:['Cancelled','रद्द भयो'],late_cancel:['Late cancellation','ढिलो रद्द'],
  absence_reported:['Absence reported','अनुपस्थिति जानकारी'],no_show:['No-show','अनुपस्थित'],disputed:['Under review','विवाद समीक्षामा'],
  escalated:['Sent to administrator','प्रशासकलाई पठाइयो'],resolved:['Resolved','समाधान भयो'],suspended:['Suspended','स्थगित'],resumed:['Resumed','पुनः सुरु'],
  revised:['Revision requested','संशोधन मागियो'],amended:['Amended','संशोधित'],requote:['New quote requested','नयाँ प्रस्ताव मागियो'],
  turn_corrected:['Rotation corrected','पालो सच्याइयो'],turn_requested:['Rotation review requested','पालो समीक्षा अनुरोध'],turn_rejected:['Turn retained','पालो यथावत्']
}
export const label=(t,k)=>t(...(labels[k]||[k,k]))
export const active=['confirmed','reconfirm','progress','partial']
export const waiting=['responses','reallocate','shortage','verification','consent']
export const ended=['cancelled','expired','released','no_show','declined']
export const tripPath=(id,local=false)=>(local?'/workflows/':'/trips/')+id
export const urgent=(x,role)=>role==='provider'?x.task.state==='offered':role==='coordinator'?['responses','shortage','reallocate','verification','reconfirm','suspended','disputed','partial'].includes(x.state):['consent','reconfirm'].includes(x.state)||x.items?.some(i=>['ready','delivered'].includes(i.state))

// Keep pending values in the mounted form. An older refresh cannot replace a newer response.
export function useTasks(path){
  const {t,user}=useAccount()
  const [result,set]=useState(null)
  const [error,fail]=useState('')
  const [busy,lock]=useState(false)
  const [offline,disconnect]=useState(false)
  const guard=useRef(false)
  const seq=useRef(0)
  const key=user.public_id+'|'+path
  const data=result?.key===key?result.data:null
  const interval=data?.poll||60
  useEffect(()=>{
    let live=true
    async function refresh(){
      if(guard.current||document.hidden)return
      const v=++seq.current
      try{
        const data=await api(path+(path.includes('?')?'&':'?')+'poll=1')
        if(live&&v===seq.current){set({key,data});disconnect(false)}
      }catch(e){
        if(live&&v===seq.current){
          if(e.status===403||e.status===404)set({key,data:{failed:true}})
          disconnect(true)
        }
      }
    }
    const timer=setInterval(refresh,interval*1000)
    const lost=()=>disconnect(true)
    refresh()
    window.addEventListener('focus',refresh)
    window.addEventListener('online',refresh)
    window.addEventListener('offline',lost)
    return ()=>{live=false;clearInterval(timer);window.removeEventListener('focus',refresh);window.removeEventListener('online',refresh);window.removeEventListener('offline',lost)}
  },[key,path,interval])
  async function reload(){
    const n=++seq.current
    try{
      const next=await api(path)
      if(n===seq.current){set({key,data:next});disconnect(false)}
    }catch(e){
      if(n===seq.current){
        if(e.status===403||e.status===404)set({key,data:{failed:true}})
        disconnect(true)
      }
    }
  }
  async function act(url,values={},done,method='POST',plain=false){
    if(guard.current)return
    guard.current=true
    ++seq.current
    lock(true)
    fail('')
    try{
      const body={...(!plain&&data?.version?{version:data.version}:{}),...values}
      const receipt=plain?await api(url,method,body):await send(user.public_id,url,body,method)
      if(receipt.invalid)fail(t('Invalid collection code. Check the code before retrying.','सङ्कलन कोड मिलेन। फेरि जाँच्नुहोस्।'))
      else done?.(receipt)
      await reload()
      window.dispatchEvent(new Event('workflow-update'))
    }catch(e){
      if(e.status===409)fail(t('This task changed or is no longer available. Review the latest status.','कार्य परिवर्तन भएको छ। पछिल्लो अवस्था जाँच्नुहोस्।'))
      else if(e.status===403)fail(t('You do not have permission for this action.','यो कार्यको अनुमति छैन।'))
      else if(e.status===400)fail(t('Check the fields and try again.','विवरण जाँचेर फेरि प्रयास गर्नुहोस्।'))
      else if(e.status===429)fail(t('Too many attempts. Try again later.','धेरै प्रयास भयो। पछि प्रयास गर्नुहोस्।'))
      else {disconnect(true);fail(t('No receipt yet. Refresh or retry the same action.','पुष्टि बाँकी। फेरि जाँच्नुहोस् वा उही प्रयास दोहोर्‍याउनुहोस्।'))}
      if([403,404,409].includes(e.status))await reload()
    }finally{guard.current=false;lock(false)}
  }
  return {data,busy,error,offline,reload,act}
}
