import {api} from './auth'

export function requestJourney(form,action,signal){
  return api('/discovery/'+action,'POST',form,false,signal)
}
export function reason(code,t){
  const messages={
    disabled:['Road estimates are unavailable. Browse published communities below.','सडक समय उपलब्ध छैन। तल प्रकाशित समुदाय हेर्नुहोस्।'],
    timeout:['Routing timed out. Try again or browse communities.','समय सकियो। फेरि प्रयास गर्नुहोस् वा समुदाय हेर्नुहोस्।'],
    unreachable:['This journey is inaccessible by the selected mode.','छानिएको सवारीले यो मार्गमा पुग्न सकिँदैन।'],
    quota:['Routing request limit reached. Try again later.','मार्ग खोज्ने सीमा पुग्यो। पछि प्रयास गर्नुहोस्।'],
    invalid:['Check the places, departure and detour limit.','स्थान, प्रस्थान र अतिरिक्त समय जाँच्नुहोस्।'],
    inconsistent:['Travel times could not be compared. Please retry.','यात्रा समय तुलना गर्न सकिएन। फेरि प्रयास गर्नुहोस्।']
  }
  return t(...(messages[code]||['Routing is unavailable. Your selections are saved for retry.','मार्ग उपलब्ध छैन। पुनः प्रयासका लागि छनोट सुरक्षित छ।']))
}
