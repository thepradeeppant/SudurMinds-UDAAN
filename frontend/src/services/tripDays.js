import {local,clock} from './marketplace'
import {time} from './planner'

export function tripDate(departure,day){
  const date=new Date(departure.slice(0,10)+'T00:00Z')
  date.setUTCDate(date.getUTCDate()+day-1)
  return date.toISOString().slice(0,10)
}

export function dayVisits(data,day,language){
  const {plan,map}=data
  const visits=new Map()
  for(const item of plan.items){
    const overnight=item.category==='stay'&&item.day===day-1&&item.end>=1440
    if(!overnight&&item.day!==day)continue
    const point=map?.anchors.find(a=>a.stop===item.stop)
    if(!visits.has(item.stop))visits.set(item.stop,{
      id:item.stop,point,items:[],name:point?local(point.profile,language).title:item.community,
      checkout:null
    })
    const visit=visits.get(item.stop)
    if(overnight)visit.checkout=clock(item.end)
    else visit.items.push(item)
  }
  return Array.from(visits.values()).map(visit=>({
    ...visit,
    start:visit.checkout??clock(visit.items[0].start),
    end:visit.items.length?time(visit.items.at(-1).end):visit.checkout
  }))
}

// Legs through stops without a scheduled activity remain part of the drive.
// The final leg belongs to the last day, as in the server's schedule.
export function dayLine(data,day){
  const {map,preferences,plan}=data
  if(!map?.boundaries||plan.issues.includes('order'))return []
  const through=d=>{
    const last=plan.items.findLast(item=>item.day<=d)
    return last?map.anchors.findIndex(p=>p.stop===last.stop):0
  }
  const start=through(day-1)
  const end=day===preferences.days?map.anchors.length-1:through(day)
  if(start<0||start>=end)return []
  return map.geometry.slice(map.boundaries[start],map.boundaries[end]+1)
}
