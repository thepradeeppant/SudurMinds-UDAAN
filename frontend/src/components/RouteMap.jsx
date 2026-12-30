import {useEffect,useEffectEvent,useRef,useState} from 'react'
import L from 'leaflet'
import 'leaflet/dist/leaflet.css'
import {useAccount} from '../services/auth'
import {pointId,position,duration} from '../services/journey'
import {local} from '../services/marketplace'
import {localLayer,mapLabels,readBasemap} from '../services/basemap'

export default function RouteMap({data,points,names,highlight,onPick}){
  const {language,t}=useAccount()
  const host=useRef(null)
  const fit=useRef(null)
  const [tiles,setTiles]=useState(false)
  const [failed,setFailed]=useState(false)
  const [offlineError,setOfflineError]=useState(false)
  const regional=data.source==='osm-local'
  const allowTiles=import.meta.env.VITE_MAP_MODE==='osm'&&(data.mode==='live'||regional)
  const pick=useEffectEvent(id=>onPick(id))
  const selectPin=useRef(null)
  const active=data.matches.findIndex(m=>pointId(m)===highlight)
  const current=data.matches[active]

  useEffect(()=>{
    const map=L.map(host.current,{scrollWheelZoom:false,zoomSnap:.25,zoomControl:false,attributionControl:false,minZoom:2,maxZoom:17})
    L.control.zoom({zoomInTitle:t('Zoom in','ठूलो बनाउनुहोस्'),zoomOutTitle:t('Zoom out','सानो बनाउनुहोस्')}).addTo(map)
    if(regional||tiles)L.control.scale({imperial:false,maxWidth:90}).addTo(map)
    const bounds=L.latLngBounds([...points,...data.direct,...data.geometry,...data.matches.map(m=>position(m.point))])
    fit.current=()=>map.fitBounds(bounds,{padding:[56,80],animate:false,maxZoom:15})
    fit.current()
    const detour=data.selected.length>0
    const line=detour?data.geometry:data.direct
    if(detour)L.polyline(data.direct,{color:'#5d6673',weight:4,dashArray:'7 8',interactive:false}).addTo(map)
    L.polyline(line,{color:'#ffffff',weight:9,interactive:false}).addTo(map)
    L.polyline(line,{color:detour?'#b34518':'#2673bf',weight:5,interactive:false}).addTo(map)

    const pins=[],markers=new Map()
    function pin(coords,style,letter,label,title,id){
      const shift=id&&points.some(p=>L.latLng(p).equals(L.latLng(coords)))?39:0
      pins.push({coords,shift,label})
      const icon=L.divIcon({className:'route-pin '+style,html:String(letter),iconSize:[33,33],iconAnchor:[16,16+shift]})
      const marker=L.marker(coords,{icon,title,keyboard:!!id,interactive:!!id,riseOnHover:true}).addTo(map)
      const el=marker.getElement()
      if(!id){el.setAttribute('aria-hidden','true');return}
      markers.set(id,marker)
      el.setAttribute('aria-label',title)
      marker.on('click',()=>pick(id))
      el.addEventListener('keydown',e=>{
        if(e.key===' '||e.key==='Enter'){e.preventDefault();e.stopPropagation();pick(id)}
      })
    }
    points.forEach((p,i)=>pin(p,'end',i?'B':'A',names[i],names[i]))
    data.matches.forEach((m,i)=>{
      const id=pointId(m)
      const title=local(m.community,language).title
      const [place,group]=title.split(' · ')
      const samePoint=points.some(p=>L.latLng(p).equals(L.latLng(position(m.point))))
      pin(position(m.point),data.selected.includes(id)?'chosen':'',i+1,
        samePoint&&group?group:place,t('Show stop ','बिसौनी हेर्नुहोस् ')+title,id)
    })
    selectPin.current=id=>{
      markers.forEach((marker,key)=>{
        const el=marker.getElement()
        el.classList.toggle('focused',key===id)
        el.setAttribute('aria-pressed',String(key===id))
        marker.setZIndexOffset(key===id?1000:0)
        if(key===id&&!map.getBounds().contains(marker.getLatLng()))map.panTo(marker.getLatLng(),{animate:false})
      })
    }
    let live=true
    let clearLabels=mapLabels(map,pins,language)
    if(tiles&&allowTiles){
      L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:17,keepBuffer:0,updateWhenIdle:true})
        .once('tileerror',()=>{if(live){setTiles(false);setFailed(true)}}).addTo(map)
    }else if(regional){
      readBasemap().then(base=>{
        if(!live)return
        localLayer(base).addTo(map)
        clearLabels()
        clearLabels=mapLabels(map,pins,language,base.labels)
        setOfflineError(false)
      }).catch(()=>{if(live)setOfflineError(true)})
    }
    const observer=new ResizeObserver(()=>{
      if(host.current?.clientWidth){map.invalidateSize();fit.current()}
    })
    observer.observe(host.current)
    return ()=>{live=false;observer.disconnect();clearLabels();map.remove()}
  },[allowTiles,data,language,names,points,t,tiles,regional])
  useEffect(()=>{selectPin.current?.(highlight)},[highlight,allowTiles,data,language,names,points,t,tiles,regional])

  return <section className="route-map" tabIndex={-1} aria-label={t('Journey map','यात्रा नक्सा')}>
    <div className="map-heading">
      <strong>{names[0]} → {names[1]}</strong>
      <button className="text-link" onClick={()=>fit.current()}>{t('Recenter','केन्द्रमा')}</button>
    </div>
    <div ref={host} className="route-canvas" role="region" aria-label={t('Stop markers','बिसौनी चिह्न')}/>
    <div className="map-caption">
      <span>{regional&&!tiles&&!offlineError?t('Offline roads','अफलाइन सडक'):t('Route','मार्ग')}</span>
      {tiles||regional?<a href="https://www.openstreetmap.org/copyright">© OpenStreetMap contributors</a>:<strong>{t('Illustrative map','साङ्केतिक नक्सा')}</strong>}
    </div>
    <div aria-live="polite">
      {current?<p className="map-selection">
        <strong>{active+1}. {local(current.community,language).title}</strong>
        {current.point['name_'+language]} · +{duration(current.individual,t)}
      </p>:data.matches.length>0&&<p>{t('Choose a number to see that community.','समुदाय हेर्न नक्साको नम्बर छान्नुहोस्।')}</p>}
    </div>
    {data.matches.length>0&&<details className="map-key">
      <summary>{t('Community names','समुदायका नाम')} · {data.matches.length}</summary>
      {data.matches.map((m,i)=><button type="button" key={pointId(m)} aria-pressed={i===active}
        onClick={()=>onPick(pointId(m))}>
        <span className="place-number">{i+1}</span>{local(m.community,language).title}
      </button>)}
    </details>}
    {detourLegend(data,t)}
    {allowTiles&&<p>{t('Loading tiles shares your IP and map area with OpenStreetMap.','नक्सा खोल्दा आईपी र क्षेत्र OpenStreetMap मा जान्छ।')}
      <button className="text-link" onClick={()=>{setTiles(!tiles);setFailed(false)}}>{tiles?t('Hide tiles','नक्सा लुकाउनुहोस्'):t('Load OpenStreetMap','OpenStreetMap खोल्नुहोस्')}</button></p>}
    {failed&&<p role="status">{t('Tiles unavailable. Returning to the local map.','नक्सा उपलब्ध छैन। स्थानीय नक्सा देखाइयो।')}</p>}
    {regional&&!tiles&&offlineError&&<p role="status">{t('Background unavailable. Showing the route only.','नक्सा उपलब्ध छैन। मार्ग मात्र देखाइएको छ।')}</p>}
  </section>
}

function detourLegend(data,t){
  return data.selected.length>0&&<p>{t('Dashed line · Direct drive · Solid line · Selected route','टुक्रे रेखा · सीधा यात्रा · ठोस रेखा · छनोट गरिएको यात्रा')}</p>
}
