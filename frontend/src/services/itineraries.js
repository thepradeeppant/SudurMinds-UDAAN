import {api} from './auth'
import {entries} from './planner'
export const path=id=>'/itineraries/'+id
export function savePlan(data,name){
  const {public_id:id,version,plan,preferences,expenses,changed,review}=data
  const body={name,preferences,expenses,items:entries(plan),estimate:plan.estimate}
  if(!id)return api('/itineraries','POST',body)
  return api(path(id)+(changed?'/acknowledge':''),changed?'POST':'PATCH',{...body,version,review})
}
export const removePlan=item=>api(path(item.public_id),'DELETE',{version:item.version})
export const revalidate=id=>api(path(id)+'/revalidate','POST')
