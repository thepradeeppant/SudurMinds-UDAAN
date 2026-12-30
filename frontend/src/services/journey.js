const storageKey='sajha.route.4'
export function tomorrow(){
  return new Date(Date.now()+86400000+345*60000).toISOString().slice(0,10)+'T07:00'
}
export function defaults(places,mode){
  return {origin:mode==='demo'?places[0]?.public_id||'':'',destination:mode==='demo'?places[1]?.public_id||'':'',
    departure:tomorrow(),transport:'car',scope:'trip',limit:30,selected:[],include_unavailable:false}
}
export function remember(form,mode){
  const {origin,destination,departure,transport,scope,limit,selected,include_unavailable}=form
  try{sessionStorage.setItem(storageKey,JSON.stringify({mode,origin,destination,departure,transport,scope,limit,selected,include_unavailable}))}catch{/* Storage is optional. */}
}
export function clearJourney(){
  try{sessionStorage.removeItem(storageKey)}catch{/* Private browsing */}
}
export function restore(places,mode){
  try{
    const s=JSON.parse(sessionStorage.getItem(storageKey))
    if(!s||s.mode!==mode)return null
    const {origin,destination,departure,transport,scope,limit,selected,include_unavailable}=s
    if(origin!==destination&&[origin,destination].every(k=>places.some(p=>p.public_id===k))
      &&typeof departure==='string'&&/^\d{4}-\d\d-\d\dT\d\d:\d\d$/.test(departure)
      && Date.parse(departure+':00+05:45')>=Date.now()-60000
      &&['car','taxi'].includes(transport)&&['stop','trip'].includes(scope)
      && Number.isInteger(limit)&&limit>=0&&limit<=180&&typeof include_unavailable==='boolean'
      &&Array.isArray(selected)&&selected.length<=3&&new Set(selected).size===selected.length
      &&selected.every(k=>typeof k==='string'&&/^[0-9a-f-]{36}$/.test(k)))
      return {origin,destination,departure,transport,scope,limit,selected,include_unavailable}
  }catch{/* Discard malformed session data. */}
  clearJourney()
  return null
}
export function nearest(places,coords){
  // Local ranking only. The device position is never retained or used for a road estimate.
  const dx=Math.cos(coords.latitude*Math.PI/180)
  const distance=p=>Math.hypot(p.latitude-coords.latitude,dx*(p.longitude-coords.longitude))
  return [...places].sort((a,b)=>distance(a)-distance(b))[0]
}
export function duration(seconds,t){
  if(seconds>0&&seconds<60)return seconds+t(' sec',' सेकेन्ड')
  const s=seconds%60
  return Math.floor(seconds/60)+t(' min',' मिनेट')+(s?' '+s+t(' sec',' सेकेन्ड'):'')
}
export const position=p=>[p.latitude,p.longitude]
export const pointId=x=>x.point.public_id
