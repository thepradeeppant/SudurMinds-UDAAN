import L from 'leaflet'

// The bundled OSM extract contains only landscape, roads and place names.
// Decode its delta-encoded polylines once, then draw visible tiles locally.
let pending
function project(path) {
  let i=0, lat=0, lng=0
  const bounds=new L.Bounds(), points=[]
  function delta(){
    let n=0, shift=0, b
    do {
      b=path.charCodeAt(i++)-63
      n|=(b&31)<<shift
      shift+=5
    } while(b>=32)
    return (n&1)?~(n>>1):n>>1
  }
  while(i<path.length){
    lat+=delta()
    lng+=delta()
    const point=L.CRS.EPSG3857.latLngToPoint(L.latLng(lat/1e5,lng/1e5),0)
    bounds.extend(point)
    points.push(point)
  }
  return {bounds,points}
}

export function readBasemap(){
  if(!pending) pending=fetch('/sudur-map.json',{credentials:'omit'}).then(response=>{
    if(!response.ok) throw Error('Map unavailable')
    return response.json()
  }).then(({layers,labels})=>{
    for(const key of Object.keys(layers)) layers[key]=layers[key].map(project)
    return {layers,labels}
  }).catch(error=>{pending=null;throw error})
  return pending
}

export function localLayer({layers}){
  const layer=L.gridLayer({tileSize:512,keepBuffer:1,updateWhenIdle:true,maxNativeZoom:16})
  layer.createTile=({x,y,z})=>{
    const canvas=document.createElement('canvas')
    const ratio=Math.min(2,window.devicePixelRatio||1)
    canvas.width=canvas.height=512*ratio
    const ctx=canvas.getContext('2d')
    ctx.scale(ratio,ratio)
    ctx.fillStyle='#f6f3e8'
    ctx.fillRect(0,0,512,512)
    ctx.lineJoin='round'
    ctx.lineCap='round'
    const scale=2**z
    const left=x*512, top=y*512
    const box=L.bounds([(left-10)/scale,(top-10)/scale],[(left+522)/scale,(top+522)/scale])
    function draw(key,color,width=0,edge){
      ctx.beginPath()
      for(const {bounds,points} of layers[key]){
        if(!bounds.intersects(box))continue
        const [first]=points
        ctx.moveTo(first.x*scale-left,first.y*scale-top)
        for(let i=1;i<points.length;i++){
          ctx.lineTo(points[i].x*scale-left,points[i].y*scale-top)
        }
        if(!width)ctx.closePath()
      }
      if(!width){ctx.fillStyle=color;ctx.fill();return}
      if(edge){ctx.lineWidth=width+1.6;ctx.strokeStyle=edge;ctx.stroke()}
      ctx.lineWidth=width
      ctx.strokeStyle=color
      ctx.stroke()
    }
    const width=Math.max(1,Math.min(6,(z-7)*.7))
    draw('forest','#d1e6c8')
    if(z>=10)draw('town','#e8e2d8')
    draw('lake','#90cbe2')
    if(z>=10)draw('stream','#add9e9',Math.max(1,width*.55))
    draw('river','#80c5e2',width+1)
    if(z>=11)draw('street','#fffefb',width*.75,z>=13?'#ded9cb':null)
    draw('road','#ffffff',width,z>=10?'#d6cfba':null)
    draw('main','#ffda88',width+1,'#dcb771')
    return canvas
  }
  return layer
}

// Keep labels out of the controls, the markers and each other's way.
export function mapLabels(map,pins,language,places=[]){
  const layer=L.layerGroup().addTo(map)
  function refresh(){
    layer.clearLayers()
    const size=map.getSize()
    if(!size.x||!size.y)return
    const occupied=[L.bounds([0,0],[52,92]),L.bounds([0,size.y-36],[110,size.y])]
    const locations=pins.map(({coords,shift})=>{
      const p=map.latLngToContainerPoint(coords).subtract([0,shift])
      occupied.push(L.bounds(p.subtract([19,19]),p.add([19,19])))
      return p
    })
    function label(point,text,important){
      const w=Math.min(170,Math.ceil([...text].length*(language==='ne'?9:7.5))+14)
      const h=important?26:19
      const shift=Math.max(w/2+5,Math.min(size.x-w/2-5,point.x))-point.x
      const moves=important?[[shift,-35],[shift,35],[w/2+21,0],[-w/2-21,0]]:[[0,0]]
      for(const move of moves){
        const mid=point.add(move)
        const rect=L.bounds(mid.subtract([w/2+2,h/2+2]),mid.add([w/2+2,h/2+2]))
        if(rect.min.x<1||rect.min.y<1||rect.max.x>size.x||rect.max.y>size.y||
           occupied.some(box=>box.intersects(rect)))continue
        occupied.push(rect)
        const node=document.createElement('span')
        node.textContent=text
        const icon=L.divIcon({html:node,iconSize:[w,h],className:important?'map-place':'map-town'})
        L.marker(map.containerPointToLatLng(mid),{icon,interactive:false,keyboard:false,zIndexOffset:-1000}).addTo(layer)
        break
      }
    }
    pins.forEach((pin,i)=>label(locations[i],pin.label,true))
    for(const [lat,lng,en,ne,kind] of places){
      if(kind==='village'&&map.getZoom()<10)continue
      const point=map.latLngToContainerPoint([lat,lng])
      if(point.x>0&&point.y>0&&point.x<size.x&&point.y<size.y)label(point,language==='ne'?ne||en:en,false)
    }
  }
  map.on('moveend resize',refresh)
  refresh()
  return ()=>{map.off('moveend resize',refresh);layer.remove()}
}
