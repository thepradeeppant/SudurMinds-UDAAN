import {useOperation,inboxPath} from './bookings'
export const path=id=>inboxPath(id)+'/allocation'
export const states={
  draft:['Awaiting proposal','प्रस्ताव बाँकी'],proposed:['Proposed','प्रस्तावित'],shortage:['Shortage','अपुग'],
  review:['Needs review','समीक्षा आवश्यक'],
  unresolved:['Needs review','जाँच आवश्यक'],held:['Held · awaiting providers','रोक्का · प्रदायकको जवाफ बाँकी'],
  partially_held:['Partially held','आंशिक रोक्का'],committed:['Provider accepted','प्रदायकले स्वीकारे'],
  expired:['Hold expired','रोक्का सकियो'],released:['Released','फुकुवा'],reallocate:['Reallocation needed','फेरि बाँड्नुहोस्'],
  declined:['Declined','अस्वीकृत'],cancelled:['Cancelled','रद्द'],amended:['Amended','संशोधित'],
  matched:['Specification linked','मापदण्ड जोडियो'],proposal:['Proposal calculated','प्रस्ताव बन्यो'],
  override:['Manual change','हातैले परिवर्तन'],override_pending:['Change pending review','परिवर्तन समीक्षामा'],
  override_approved:['Change approved','परिवर्तन स्वीकृत'],override_rejected:['Change rejected','परिवर्तन अस्वीकृत'],
  extended:['Hold extended','रोक्का थपियो'],ineligible:['No longer eligible','अब अयोग्य'],accepted:['Provider accepted','प्रदायकले स्वीकारे'],
  requote:['New quote requested','नयाँ मूल्य मागियो']
}
export const reasons={
  first:['No previous turn','पहिले पालो पाएको छैन'],rotation:['Oldest eligible turn','सबैभन्दा पुरानो पालो'],
  named:['Named offering only','तोकिएको सेवा मात्र'],override:states.override,
  unmatched:['Match a specification first','पहिले मापदण्ड जोड्नुहोस्'],permission:['Permission unavailable','अनुमति उपलब्ध छैन'],
  paused:['Participation paused or disabled','सहभागिता रोकिएको छ'],stock:['No usable stock or pickup slot','मौज्दात वा समय उपलब्ध छैन'],
  capacity:['Capacity or time unavailable','क्षमता वा समय उपलब्ध छैन'],price:['Price differs · revise quote','मूल्य फरक छ · प्रस्ताव सच्याउनुहोस्'],
  pickup:['Incompatible pickup','सङ्कलन मिलेन'],diet:['Dietary requirement differs','खानाको आवश्यकता मिलेन'],
  declined:states.declined,specification:['Specification needs review','मापदण्ड जाँच्नुहोस्']
}
export const overrides={
  unavailable:['Provider unavailable','प्रदायक उपलब्ध छैन'],quality:['Quality or specification','गुणस्तर वा मापदण्ड'],
  preference:['Agreed traveller preference','यात्रीको सहमत प्राथमिकता'],access:['Accessibility','पहुँच'],
  pickup:['Pickup or transport','सङ्कलन वा यातायात'],decline:['Provider decline','प्रदायकले अस्वीकार गरे'],
  emergency:['Emergency','आपतकालीन'],other:['Other exception','अन्य अपवाद']
}
export function useAllocation(data){
  const op=useOperation()
  function send(action,body={},done){
    const url=action.startsWith('/')?action:action==='preview'||action==='match'?path(data.partId)+'/'+action:'/allocations/'+data.id+'/'+action
    op.act(url,{version:data.version,part_version:data.part_version,...body},done)
  }
  return {...op,send}
}
