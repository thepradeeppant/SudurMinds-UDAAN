import {useEffect,useRef,useState} from 'react'
import L from 'leaflet'
import 'leaflet/dist/leaflet.css'
import {useAccount,useResource} from '../services/auth'
import {pointId,position} from '../services/journey'
import {local} from '../services/marketplace'

export default function RouteMap({data,points,names,highlight,onPick}){
  const {language,t}=useAccount()
  const host=useRef(null)
  const fit=useRef(null)
  const [tiles,setTiles]=useState(false)
  const [failed,setFailed]=useState(false)
  const outline=useResource(data.source==='osm-local'?'/discovery/outline':null)
  const allowTiles=import.meta.env.VITE_MAP_MODE==='osm'&&(data.mode==='live'||data.source==='osm-local')
  useEffect(()=>{
    const map=L.map(host.current,{scrollWheelZoom:false,zoomSnap:.25,zoomControl:false,attributionControl:false,minZoom:2,maxZoom:17})
    L.control.zoom({zoomInTitle:t('Zoom in','ठूलो बनाउनुहोस्'),zoomOutTitle:t('Zoom out','सानो बनाउनुहोस्')}).addTo(map)
    if(!tiles&&outline?.districts){
      Object.entries(outline.districts).forEach(([name,points],i)=>{
        L.polygon(points,{interactive:false,fillColor:['#e3eacf','#d5e7dc','#f4e8cf'][i%3],color:'#92a58e',fillOpacity:.86,weight:1})
          .bindTooltip(name,{permanent:true,direction:'center',className:'district-name'}).addTo(map)
      })
    }
    if(tiles&&allowTiles){
      L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:17,keepBuffer:0,updateWhenIdle:true})
        .once('tileerror',()=>{setTiles(false);setFailed(true)}).addTo(map)
    }
    const bounds=L.latLngBounds([...data.direct,...data.geometry,...data.matches.map(m=>position(m.point))])
    fit.current=()=>map.fitBounds(bounds,{padding:[48,56],animate:false,maxZoom:15})
    fit.current()
    L.polyline(data.direct,{color:'#415f55',weight:4,dashArray:data.selected.length?'8 8':undefined,interactive:false}).addTo(map)
    if(data.selected.length){
      L.polyline(data.geometry,{color:'#fffdf4',weight:10,interactive:false}).addTo(map)
      L.polyline(data.geometry,{color:'#b34518',weight:5,interactive:false}).addTo(map)
    }
    function pin(coords,style,letter,title,action){
      const overlap=action&&points.some(p=>L.latLng(p).equals(L.latLng(coords)))
      const icon=L.divIcon({className:'route-pin '+style,html:String(letter),iconSize:[36,36],iconAnchor:overlap?[18,56]:[18,18]})
      const marker=L.marker(coords,{icon,title,keyboard:!!action,interactive:!!action}).addTo(map)
      const el=marker.getElement()
      if(action){
        el.setAttribute('aria-label',title)
        el.setAttribute('aria-pressed',String(style.includes('focused')))
        marker.on('click',action)
        el.addEventListener('keydown',e=>{
          if(e.key===' '||e.key==='Enter'){e.preventDefault();e.stopPropagation();action()}
        })
      }else el.setAttribute('aria-hidden','true')
    }
    points.forEach((p,i)=>pin(p,'end',i?'B':'A',names[i]))
    data.matches.forEach(m=>{
      const id=pointId(m)
      const chosen=data.selected.indexOf(id)
      pin(position(m.point),(chosen>=0?'chosen ':'')+(highlight===id?'focused':''),chosen>=0?chosen+1:'•',
        t('Show stop ','बिसौनी हेर्नुहोस् ')+local(m.community,language).title,()=>onPick(id))
    })
    const observer=new ResizeObserver(()=>{
      if(host.current?.clientWidth){map.invalidateSize();fit.current()}
    })
    observer.observe(host.current)
    return ()=>{observer.disconnect();map.remove()}
  },[allowTiles,data,highlight,language,names,onPick,points,t,tiles,outline])
  return <section className="route-map" tabIndex={-1} aria-label={t('Journey map','यात्रा नक्सा')}>
    <div ref={host} className="route-canvas" role="region" aria-label={t('Stop markers','बिसौनी चिह्न')}/>
    <div className="map-caption">
      <strong>{tiles||data.source==='osm-local'?<a href="https://www.openstreetmap.org/copyright">© OpenStreetMap contributors</a>:t('Illustrative map','साङ्केतिक नक्सा')}</strong>
      <button className="text-link" onClick={()=>fit.current()}>{t('Recenter','केन्द्रमा')}</button>
    </div>
    <p>A · {names[0]} &nbsp; → &nbsp; B · {names[1]}</p>
    {data.selected.length>0&&<p>{t('Dashed line · Direct drive · Solid line · Selected route','टुक्रे रेखा · सीधा यात्रा · ठोस रेखा · छनोट गरिएको यात्रा')}</p>}
    {allowTiles&&<p>{t('Loading tiles shares your IP and map area with OpenStreetMap.','नक्सा खोल्दा आईपी र क्षेत्र OpenStreetMap मा जान्छ।')}
      <button className="text-link" onClick={()=>{setTiles(!tiles);setFailed(false)}}>{tiles?t('Hide tiles','नक्सा लुकाउनुहोस्'):t('Load OpenStreetMap','OpenStreetMap खोल्नुहोस्')}</button></p>}
    {failed&&<p role="status">{t('Tiles unavailable. Showing a diagram.','नक्सा उपलब्ध छैन। साङ्केतिक नक्सा देखाइयो।')}</p>}
  </section>
}
