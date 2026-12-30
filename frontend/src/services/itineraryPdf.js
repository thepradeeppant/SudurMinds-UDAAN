import {PDFDocument,StandardFonts,rgb} from 'pdf-lib'
import {fees,money,time} from './planner'
import {clock,labels,local} from './marketplace'
import {dayVisits,tripDate} from './tripDays'

const ink=rgb(.07,.24,.20), muted=rgb(.26,.36,.32), rust=rgb(.61,.25,.10)
const paper=rgb(.92,.95,.9),white=rgb(1,1,1)
const width=595,height=842,left=38,right=557,bottom=784

export async function itineraryPdf(data,language){
  const t=(en,ne)=>language==='ne'?ne:en
  const {plan,preferences:p,expenses,map}=data
  const s=plan.summary
  const doc=await PDFDocument.create()
  const regular=await doc.embedFont(StandardFonts.Helvetica)
  const bold=await doc.embedFont(StandardFonts.HelveticaBold)
  doc.setTitle('Sajha Yatra · '+p.departure.slice(0,10))
  const canvas=document.createElement('canvas')
  const ctx=canvas.getContext('2d')
  const cache=new Map()
  let page,y

  // Standard PDF fonts cover Latin text. For other scripts let the browser
  // shape whole runs (including Devanagari conjuncts) before embedding them.
  const family='"Nirmala UI", "Noto Sans Devanagari", sans-serif'
  const native=text=>/^[\x20-\x7e\u00a0-\u00ff–—’]*$/.test(text)
  function measure(text,size,heavy){
    if(native(text))return (heavy?bold:regular).widthOfTextAtSize(text,size)
    ctx.font=(heavy?'bold ':'')+size+'px '+family
    return ctx.measureText(text).width
  }
  async function draw(value,x,top,size=10,heavy=false,color=ink,alignRight=false){
    const text=String(value).replace(/\s+/g,' ').trim()
    if(!text)return
    const font=heavy?bold:regular
    const w=measure(text,size,heavy)
    const start=alignRight?x-w:x
    if(native(text)){
      page.drawText(text,{x:start,y:height-top-size,size,font,color})
      return
    }
    const key=[text,size,heavy,color.red,color.green,color.blue].join('|')
    if(!cache.has(key)){
      const scale=4
      canvas.width=Math.ceil((w+6)*scale)
      canvas.height=Math.ceil(size*2*scale)
      ctx.scale(scale,scale)
      ctx.font=(heavy?'bold ':'')+size+'px '+family
      ctx.fillStyle='rgb('+[color.red,color.green,color.blue].map(v=>Math.round(v*255)).join(',')+')'
      ctx.fillText(text,3,size*1.35)
      cache.set(key,{image:await doc.embedPng(canvas.toDataURL('image/png')),w:canvas.width/scale,h:canvas.height/scale})
    }
    const run=cache.get(key)
    page.drawImage(run.image,{x:start-3,y:height-top+size*.35-run.h,width:run.w,height:run.h})
  }
  function wrap(value,limit,size,heavy=false){
    const lines=[]
    let current=''
    for(const word of value.trim().split(/\s+/)){
      const next=current?current+' '+word:word
      if(measure(next,size,heavy)<=limit){current=next;continue}
      if(current)lines.push(current)
      current=''
      for(const char of word){
        if(current&&measure(current+char,size,heavy)>limit){
          lines.push(current)
          current=''
        }
        current+=char
      }
    }
    if(current)lines.push(current)
    return lines
  }
  function rect(top,h,color,x=left,w=right-left){
    page.drawRectangle({x,y:height-top-h,width:w,height:h,color})
  }
  async function newPage(){
    page=doc.addPage([width,height])
    rect(0,6,ink,0,width)
    await draw('Sajha Yatra',left,26,18,true)
    await draw(t('Travel plan  ·  Nepal time','यात्रा योजना  ·  नेपाल समय'),right,31,10,true,muted,true)
    rect(59,1,paper)
    y=75
  }
  async function room(h){if(y+h>bottom)await newPage()}
  async function row(label,value,heavy=false){
    const lines=wrap(label,340,10,heavy)
    await room(18*lines.length+5)
    await draw(value,right,y,10,heavy,ink,true)
    for(const line of lines){await draw(line,left,y,10,heavy,heavy?ink:muted);y+=18}
    y+=3
  }
  await newPage()
  const title=data.name||t('Your itinerary','तपाईंको यात्रा')
  for(const line of wrap(title,515,21,true)){
    await draw(line,left,y,21,true)
    y+=30
  }
  if(map){
    const route=[map.anchors[0],map.anchors.at(-1)].map(a=>a['name_'+language]).join('  -  ')
    for(const line of wrap(route,515,12,true)){await draw(line,left,y,12,true);y+=19}
  }
  await draw(p.departure.replace('T','  ·  ')+'   /   '+p.days+t(p.days===1?' day':' days',' दिन')+'   /   '+p.travellers+t(p.travellers===1?' traveller':' travellers',' यात्री'),left,y,10,false,muted)
  y+=21
  if(data.changed||plan.issues.length){
    await draw(t('Draft · Review changes, missing costs or conflicts before booking.','मस्यौदा · बुकिङअघि परिवर्तन, बाँकी खर्च वा समस्या जाँच्नुहोस्।'),left,y,10,true,rust)
    y+=20
  }
  y+=6
  rect(y,66,ink)
  const stats=[
    [s.missing.length?t('Known subtotal','ज्ञात जम्मा'):t('Estimated total','अनुमानित जम्मा'),s.total],
    [t('Per traveller','प्रति यात्री'),Math.round(s.total/p.travellers)],
    [t('Projected local spend','स्थानीय खर्च अनुमान'),s.local]
  ]
  for(const [i,[label,value]] of stats.entries()){
    const x=left+15+i*173
    await draw(label,x,y+12,10,false,white)
    await draw(money(value),x,y+31,measure(money(value),14,true)>150?11:14,true,white)
  }
  y+=84
  await row(t('Activities, products and stays','गतिविधि, उत्पादन र बास'),money(plan.items.reduce((sum,item)=>sum+item.cost,0)))
  for(const [key,label] of Object.entries(fees)){
    if(Object.hasOwn(expenses,key)&&expenses[key]!==0)await row(t(...label),expenses[key]==null?t('Unknown','अज्ञात'):money(expenses[key]))
  }
  await row(t('Group budget','समूहको बजेट'),money(s.budget),true)
  await row(s.remaining<0?t('Over budget','बजेटभन्दा बढी'):s.missing.length?t('Remaining before unknown costs','अज्ञात खर्चअघि बाँकी'):t('Remaining budget','बाँकी बजेट'),money(Math.abs(s.remaining)),true)
  for(let day=1;day<=p.days;day++){
    const items=plan.items.filter(x=>x.day===day)
    const visits=dayVisits(data,day,language)
    const heading=async continued=>{
      rect(y,32,paper)
      await draw(t('Day','दिन')+' '+day+'   /   '+tripDate(p.departure,day)+(continued?t('  ·  continued','  ·  बाँकी'):''),left+10,y+9,11,true)
      if(!continued)await draw(money(items.reduce((sum,item)=>sum+item.cost,0)),right-10,y+9,11,true,ink,true)
      y+=43
    }
    y+=10
    await room(145)
    await heading(false)
    const checkout=visits.find(v=>v.checkout)
    if(checkout)await row(t('Checkout · ','चेकआउट · ')+checkout.name,checkout.checkout)
    if(!items.length)await row(t('No activities scheduled','गतिविधि तय गरिएको छैन'),'—')
    for(const item of items){
      const visit=visits.find(v=>v.id===item.stop)
      const name=local(item,language).title
      const point=visit.point?.['name_'+language]
      const where=[visit.name,point].filter(Boolean).join(' · ')
      const quantity=['kg','100g'].includes(item.unit)?item.quantity+' g · ':item.quantity+' × '
      const details=quantity+money(item.price)+' / '+t(...labels[item.unit])+(item.travel?'  ·  '+item.travel+t(' min drive',' मिनेट सवारी'):'')
      const lines=[...wrap(name,300,11,true).map(text=>[text,11,true,ink]),
        ...wrap(where,300,9.5).map(text=>[text,9.5,false,muted]),
        ...wrap(details,300,9.5).map(text=>[text,9.5,false,muted])]
      if(y+lines.length*16+10>bottom){await newPage();await heading(true)}
      await draw(clock(item.start)+' – '+time(item.end),left,y+1,9.5,true,rust)
      await draw(money(item.cost),right,y,10,true,ink,true)
      for(const [line,size,heavy,color] of lines){await draw(line,left+99,y,size,heavy,color);y+=16}
      y+=5
      rect(y,1,paper)
      y+=10
    }
  }
  if(plan.arrival!=null){
    const end=map?.anchors.at(-1)?.['name_'+language]
    const drive=plan.final_leg?t(' · '+plan.final_leg+' min drive',' · '+plan.final_leg+' मिनेट सवारी'):''
    await row((end||t('Arrival at destination','गन्तव्यमा आगमन'))+drive,time(plan.arrival),true)
  }
  for(const [i,sheet] of doc.getPages().entries()){
    page=sheet
    rect(794,1,paper)
    const note=data.demo?t('Demo · Illustrative estimates only. No booking confirmed.','नमुना · अनुमान मात्र। बुकिङ पुष्टि भएको छैन।'):
      t('Planning estimate only. Confirm availability and prices before travel.','योजना अनुमान मात्र हो। यात्राअघि उपलब्धता र मूल्य जाँच्नुहोस्।')
    await draw(note,left,806,9,false,muted)
    await draw((i+1)+' / '+doc.getPageCount(),right,806,9,true,ink,true)
  }
  return doc.save()
}
