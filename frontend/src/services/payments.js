import {paisa} from './finance'
export function entry(x,values,settlement){
 const data={part:x.part,version:x.version,...values,amount:paisa(values.amount)}
 if(settlement||x.kind!=='group')data.earning=x.id
 return data
}
