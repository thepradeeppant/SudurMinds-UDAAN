import {useAccount} from '../services/auth'

const errors={
 capacity:['Choose a service with space for your group.','समूह अट्ने सेवा छान्नुहोस्।'],
 access:['Required access is unconfirmed. Choose another service.','आवश्यक पहुँच पुष्टि भएन। अर्को सेवा छान्नुहोस्।'],
 diet:['A meal lacks the required dietary confirmation.','भोजनको आवश्यकता पुष्टि भएन।'],
 stock:['Reduce the product quantity or replace it.','परिमाण घटाउनुहोस् वा बदल्नुहोस्।'],
 notice:['Allow more advance notice.','अग्रिम समय बढाउनुहोस्।'],
 closed:['Choose an open day and time.','खुला दिन र समय छान्नुहोस्।'],
 order:['Keep communities in the selected route order.','बिसौनीको क्रम मिलाउनुहोस्।'],
 overlap:['Activities overlap. Move one to a different time.','समय जुध्यो। समय बदल्नुहोस्।'],
 arrival:['Allow more travel or transition time.','यात्रा वा तयारी समय बढाउनुहोस्।'],
 deadline:['Choose an earlier finish or change the arrival limit.','छिटो सक्नुहोस् वा आगमन सीमा बदल्नुहोस्।'],
 window:['Check your daily travel hours.','दैनिक समय जाँच्नुहोस्।'],
 night:['Check each overnight stay and its dates.','बास र मिति जाँच्नुहोस्।'],
 rooms:['Check the number of rooms and beds.','कोठा र ओछ्यान जाँच्नुहोस्।'],
 occupancy:['Room suitability is unverified. Confirm the room quantity.','कोठाको क्षमता पुष्टि भएको छैन।'],
 budget:['Reduce costs or increase the budget.','खर्च घटाउनुहोस् वा बजेट बढाउनुहोस्।'],
 quantity:['Check the billing quantity.','तिर्ने परिमाण जाँच्नुहोस्।'],
 locked:['A locked item conflicts. Unlock it before changing it.','ताल्चा लागेको सेवा जुध्यो। पहिले खोल्नुहोस्।'],
 required:['A must-have is missing. Check your dates or required interests.','अनिवार्य अनुभव छुट्यो। मिति वा रुचि जाँच्नुहोस्।'],
 interests:['Select a matching experience or change interests.','मिल्ने अनुभव छान्नुहोस् वा रुचि बदल्नुहोस्।'],
 empty:['Add an experience.','अनुभव थप्नुहोस्।'],
 costs:['Budget unconfirmed. Check unknown charges.','खर्च नखुलेकोले बजेट पुष्टि भएन।'],
 point:['Choose a current approved meeting point.','हाल स्वीकृत भेट्ने स्थान छान्नुहोस्।'],
 routing:['Driving time is unavailable. Travel feasibility is unconfirmed.','सवारी समय उपलब्ध छैन। यात्रा पुष्टि भएन।'],
 detour:['Choose fewer stops or revise the detour limit.','बिसौनी घटाउनुहोस् वा सीमा बदल्नुहोस्।'],
 unavailable:['An offering is unavailable. Review before saving.','सेवा उपलब्ध छैन। सुरक्षित गर्नुअघि जाँच्नुहोस्।'],
 past:['This departure is in the past.','प्रस्थानको समय बितिसक्यो।']
}
export default function PlanConflicts({issues}){
  const {t}=useAccount()
  return issues?.length?<ul className="issues" role="alert">{issues.map(k=><li key={k}>{t(...errors[k])}</li>)}</ul>:null
}
