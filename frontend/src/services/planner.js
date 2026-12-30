import {api} from './auth'
import {clock} from './marketplace'

export const money=paisa=>'NPR '+(paisa/100).toLocaleString('en-US',{maximumFractionDigits:2})
export const minute=time=>Number(time.slice(0,2))*60+Number(time.slice(3))
export const time=n=>clock(n)+(n>=1440?' (+1)':'')
export const modes={budget:['Budget Friendly','बजेटमैत्री'],best_experience:['Best Experience','उत्कृष्ट अनुभव'],impact:['Community Impact','सामुदायिक प्रभाव']}
export const interests={food:['Local food','स्थानीय खाना'],culture:['Culture','संस्कृति'],nature:['Wildlife & nature','वन्यजन्तु र प्रकृति'],farm:['Farm life','कृषि जीवन'],craft:['Arts & crafts','कला र हस्तकला'],workshop:['Workshops','कार्यशाला'],shopping:['Local shopping','स्थानीय किनमेल'],stay:['Homestays','होमस्टे']}
export const fees={transport:['Transport','यातायात'],park:['Park fees','प्रवेश शुल्क'],tax:['Additional taxes','थप कर'],lodging:['Own accommodation','आफ्नै बास'],other:['Other expenses','अन्य खर्च']}
export const names={local:['Community','समुदाय'],external:['External','बाह्य'],unknown:['Unclassified','वर्गीकरण बाँकी']}
export function preferences(route){
  const {origin,destination,departure,transport,scope,limit,selected}=route
  return {origin,destination,departure,transport,scope,limit,selected,days:1,travellers:1,budget_paisa:500000,budget_basis:'group',
    interests:[],required:[],mode:'best_experience',accommodation:'none',access:[],prefer_access:[],diet:'',diet_required:false,
    rooms:null,window_start:420,window_end:1140,latest:1140}
}
export function entries(plan){
  return plan.items.map(({id,day,start,quantity,locked})=>({id,day,start,quantity,locked}))
}
export function requestPlan(action,preferences,expenses,items=[],signal){
  return api('/planner/'+action,'POST',{preferences,expenses,items},false,signal)
}
export function samplePlan(sample,places){
  const p=preferences({...sample,origin:places[0].public_id,destination:places[1].public_id,selected:[sample.stop],scope:'trip',limit:30,transport:'car'})
  return requestPlan('recalculate',{...p,days:2,accommodation:'community'},{transport:0,tax:0,park:0},sample.items)
}
