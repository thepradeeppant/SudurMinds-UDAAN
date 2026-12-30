import {useEffect,useMemo,useRef,useState} from 'react'
import L from 'leaflet'
import 'leaflet/dist/leaflet.css'
import {useAccount} from '../services/auth'
import {position} from '../services/journey'
import {localLayer,mapLabels,readBasemap} from '../services/basemap'
import {dayLine,dayVisits,tripDate} from '../services/tripDays'

export default function DayMap({data,day}){
  const {t,language}=useAccount()
  const canvas=useRef(null)
  const controls=useRef(null)
  const [selected,select]=useState(null)
  const [failed,fail]=useState(false)
  const visits=useMemo(()=>dayVisits(data,day,language),[data,day,language])
  const {map:route,preferences:p,plan}=data
  const regional=plan.source==='osm-local'
  const current=visits.find(v=>v.id===selected)??visits[0]
  const active=current?.id
  useEffect(()=>{
    if(!route||!canvas.current)return
    const map=L.map(canvas.current,{attributionControl:false,scrollWheelZoom:false,zoomSnap:.25,minZoom:2,maxZoom:16})
      .setView(position(route.anchors[0]),10)
    const pins=[]
    const markers=new Map()
    const line=dayLine(data,day)
    const bounds=L.latLngBounds(line)
    if(route.geometry.length>1){
      L.polyline(route.geometry,{color:'#788783',weight:3,dashArray:'5 6',interactive:false}).addTo(map)
    }
    if(line.length>1){
      L.polyline(line,{color:'#fff',weight:8,interactive:false}).addTo(map)
      L.polyline(line,{color:'#226eb6',weight:4.5,interactive:false}).addTo(map)
    }
    const ends=[]
    function pin(point,letter,label,id){
      const coords=position(point)
      bounds.extend(coords)
      const shift=id&&ends.some(x=>L.latLng(x).equals(L.latLng(coords)))?38:0
      pins.push({coords,label:label.split(' · ')[0],shift})
      if(!id)ends.push(coords)
      const icon=L.divIcon({className:'route-pin'+(id?'':' end'),html:String(letter),iconSize:[33,33],iconAnchor:[16,16+shift]})
      const marker=L.marker(coords,{icon,title:label,interactive:!!id,keyboard:!!id}).addTo(map)
      const el=marker.getElement()
      if(!id){el.setAttribute('aria-hidden','true');return}
      markers.set(id,marker)
      el.setAttribute('aria-label',t('Show visit to ','बिसौनी हेर्नुहोस् ')+label)
      marker.on('click',()=>select(id))
      el.addEventListener('keydown',e=>{
        if(e.key==='Enter'||e.key===' '){e.preventDefault();e.stopPropagation();select(id)}
      })
    }
    const from=route.anchors[0],to=route.anchors.at(-1)
    if(day===1)pin(from,'A',from['name_'+language])
    if(day===p.days)pin(to,'B',to['name_'+language])
    visits.forEach((v,i)=>{if(v.point)pin(v.point,i+1,v.name,v.id)})
    if(!bounds.isValid())bounds.extend(L.latLngBounds(route.geometry))
    const fit=()=>map.fitBounds(bounds,{padding:[48,63],animate:false,maxZoom:13})
    fit()
    controls.current={fit,markers,map}
    let alive=true
    let clear=mapLabels(map,pins,language)
    if(regional){
      readBasemap().then(base=>{
        if(!alive)return
        localLayer(base).addTo(map)
        clear()
        clear=mapLabels(map,pins,language,base.labels)
        fail(false)
      }).catch(()=>{if(alive)fail(true)})
    }
    const resize=new ResizeObserver(()=>{map.invalidateSize();fit()})
    resize.observe(canvas.current)
    return ()=>{alive=false;resize.disconnect();clear();map.remove();controls.current=null}
  },[route,data,day,language,p.days,regional,t,visits])

  useEffect(()=>{
    controls.current?.markers.forEach((marker,id)=>{
      marker.getElement().classList.toggle('chosen',id===active)
      marker.getElement().setAttribute('aria-pressed',String(id===active))
      marker.setZIndexOffset(active===id?1000:0)
    })
  },[active,visits,route,t])
  function focus(id){
    select(id)
    const view=controls.current
    const marker=view?.markers.get(id)
    if(marker)view.map.panTo(marker.getLatLng(),{animate:false})
  }
  const title=t('Day','दिन')+' '+day+' · '+tripDate(p.departure,day)
  return <section className="day-map" aria-label={t('Community map','समुदायको नक्सा')}>
    <div className="map-heading"><b>{title}</b>
      {route&&<button type="button" className="text-link" onClick={()=>controls.current?.fit()}>{t('Recenter','केन्द्रमा')}</button>}
    </div>
    {route?<><div className="route-canvas" ref={canvas} role="region" aria-label={title}/>
      <div className="map-caption">
        <span>{plan.source==='controlled'?t('Illustrative route','साङ्केतिक मार्ग'):
          dayLine(data,day).length>1?t('Blue line · This day’s drive','नीलो रेखा · यस दिनको यात्रा'):t('Full route · Day markers','पूरै मार्ग · दिनका बिसौनी')}</span>
        {plan.source!=='controlled'&&<a href="https://www.openstreetmap.org/copyright">© OpenStreetMap contributors</a>}
      </div>
      {regional&&failed&&<p role="status">{t('Background unavailable. Showing the route only.','पृष्ठभूमि उपलब्ध छैन। मार्ग मात्र देखाइएको छ।')}</p>}
    </>:<p>{t('Map unavailable. Check the route and meeting points.','नक्सा उपलब्ध छैन। मार्ग र भेट्ने ठाउँ जाँच्नुहोस्।')}</p>}
    <div className="visit-list">
      {visits.map((v,i)=><button type="button" key={v.id} disabled={!v.point} aria-pressed={v.id===active} onClick={()=>focus(v.id)}>
        <span className="place-number">{i+1}</span><b>{v.name}</b>
        <span>{v.start}{v.end!==v.start?' – '+v.end:''}</span>
      </button>)}
    </div>
    <p aria-live="polite">{current?<>{current.point?.['name_'+language]}{current.checkout&&' · '+t('Checkout','चेकआउट')+' '+current.checkout}
      {current.items.length>0&&' · '+t('Activities','गतिविधि')+' '+current.items.length}</>:t('No community visits scheduled for this day.','यो दिन कुनै समुदाय भ्रमण तय गरिएको छैन।')}</p>
  </section>
}
