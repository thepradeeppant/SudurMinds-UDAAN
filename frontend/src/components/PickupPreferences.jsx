import {useAccount} from '../services/auth'
import {alternatives} from '../services/bookings'
import {clock} from '../services/marketplace'
import {minute} from '../services/planner'

export function WindowFields({data,set,prefix=''}){
  const {t}=useAccount()
  return <div className="rq-grid">{['start','end'].map((key,i)=><label key={key}>{i?t('Until','सम्म'):t('From','देखि')}
    <input required type="time" value={data[prefix+key]==null?'':clock(data[prefix+key])} onChange={e=>set({[prefix+key]:e.target.value?minute(e.target.value):null})}/>
  </label>)}</div>
}
export function PickupFields({data,points,set}){
  const {t}=useAccount()
  return <fieldset><legend>{t('Pickup window in Nepal time','सङ्कलन समय (नेपाल)')}</legend>
    <label>{t('Public collection point','सार्वजनिक सङ्कलन स्थल')}<select required value={data.pickup||''} onChange={e=>set({pickup:e.target.value})}>
      <option value="">{t('Select a point','स्थान छान्नुहोस्')}</option>
      {Object.entries(points).map(([id,title])=><option key={id} value={id}>{title}</option>)}
    </select></label>
    {!Object.keys(points).length&&<p role="alert">{t('No verified pickup point available.','प्रमाणित सङ्कलन स्थल उपलब्ध छैन।')}</p>}
    <WindowFields data={data} set={set} prefix="pickup_"/>
  </fieldset>
}
export default function PickupPreferences({data,set}){
  const {t}=useAccount()
  const selected=data.alternatives||[]
  return <>
    <p>{t('Optional details go to this community’s coordinators. Leave out participant names and home addresses.','यी वैकल्पिक विवरण समुदायका संयोजकले देख्छन्। सहभागीका नाम वा घरको ठेगाना नलेख्नुहोस्।')}</p>
    {Object.entries({diet:t('Dietary needs','खानाको आवश्यकता'),access:t('Accessibility needs','पहुँचको आवश्यकता'),instructions:t('Other instructions','थप निर्देशन')}).map(([key,name])=><label key={key}>{name}<input maxLength={400} value={data[key]||''} onChange={e=>set({[key]:e.target.value})}/></label>)}
    <label><input type="checkbox" checked={!!data.share_phone} onChange={e=>set({share_phone:e.target.checked,phone:''})}/> {t('I agree to share my phone with local coordinators','स्थानीय संयोजकलाई फोन नम्बर दिन सहमत छु')}</label>
    {data.share_phone&&<label>{t('Phone with country code or Nepal mobile','देशको कोडसहित फोन वा नेपाली मोबाइल')}<input type="tel" required maxLength={16} value={data.phone||''} onChange={e=>set({phone:e.target.value})}/></label>}
    <fieldset><legend>{t('Allow proposals for','यी विकल्प प्रस्ताव गर्न दिनुहोस्')}</legend>
      {Object.entries(alternatives).map(([k,name])=><label key={k}><input type="checkbox" checked={selected.includes(k)} onChange={e=>set({alternatives:e.target.checked?[...selected,k]:selected.filter(x=>x!==k)})}/> {t(...name)}</label>)}
      <label><input type="checkbox" checked={!!data.partial} onChange={e=>set({partial:e.target.checked})}/> {t('Partial quantities','आंशिक परिमाण')}</label>
    </fieldset>
    <small>{t('Every change needs your approval.','हरेक परिवर्तनमा तपाईंको सहमति चाहिन्छ।')}</small>
  </>
}
