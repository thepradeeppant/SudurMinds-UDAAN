import {useState} from 'react'
import {useAccount} from '../services/auth'
import {categories,labels,units,paisa,options,readContent} from '../services/marketplace'
import {Action,Field} from './Forms'
import {ContentFields} from './ProfileForm'

export default function ListingForm({item={},path}){
  const {t}=useAccount()
  const [category,setCategory]=useState(item.category||'workshop')
  const [free,setFree]=useState(!!item.free)
  const product=category==='product'
  const edit=!!item.public_id
  const num=(name,label,min=0,max=100000,defaultValue=min)=><Field label={label} type="number" name={name} min={min} max={max} defaultValue={item[name]??item.content?.[name]??defaultValue}/>
  function values(v){
    const offer={category,free,unit:v.unit||item.unit,price:free?0:paisa(v.price),content:readContent(v)}
    for(const k of ['duration','capacity','minimum','notice','preparation','rooms','beds'])if(k in v)offer[k]=Number(v[k])
    if(v.occupancy)offer.occupancy=Number(v.occupancy)
    if(v.dietary)offer.dietary=v.dietary
    offer.beneficiary=v.beneficiary
    if(v.interest)offer.interest=v.interest
    if(product)Object.assign(offer,{point:v.point,instructions:v.instructions})
    return edit?{offer,version:item.version}:offer
  }
  return <Action path={path} method={edit?'PATCH':'POST'} label={t('Save draft','मस्यौदा राख्नुहोस्')} values={values} refresh
    confirm={item.state==='published'&&t('Editing will hide this listing until reviewed. Continue?','समीक्षासम्म यो सूची लुक्छ। अघि बढ्ने?')}>
    <label>{t('Category','वर्ग')}<select name="category" disabled={edit} value={category} onChange={e=>setCategory(e.target.value)}>
      {options(categories,t).map(o=><option value={o.value} key={o.value}>{o.label}</option>)}
    </select></label>
    <ContentFields item={item} listing/>
    <label>{t('Recipient of spending','खर्च प्राप्तकर्ता')}<select name="beneficiary" defaultValue={item.beneficiary||'local'}>
      <option value="local">{t('Local provider','स्थानीय प्रदायक')}</option><option value="external">{t('Outside operator','बाह्य सञ्चालक')}</option><option value="unknown">{t('Unconfirmed','पुष्टि नभएको')}</option>
    </select></label>
    {category==='meal'&&<Field name="dietary" label={t('Confirmed dietary options, comma separated','पुष्टि गरिएका खाना विकल्प, अल्पविरामले छुट्याउनुहोस्')} required={false} defaultValue={item.dietary}/>}
    {['workshop','product'].includes(category)&&<label><input type="checkbox" name="interest" value="craft" defaultChecked={item.interest==='craft'}/> {t('Arts and crafts','कला र हस्तकला')}</label>}
    <label><input type="checkbox" checked={free} onChange={e=>setFree(e.target.checked)}/> {t('Explicitly free','निःशुल्क')}</label>
    {!free&&<Field name="price" label={t('Price in NPR','मूल्य रु')} type="number" step="0.01" min="0.01" max="100000000" defaultValue={item.price?item.price/100:''}/>}
    <label>{t('Price unit','मूल्य एकाइ')}<select key={category} name="unit" defaultValue={item.unit} disabled={edit&&product}>
      {units[category].map(k=><option key={k} value={k}>{t(...labels[k])}</option>)}
    </select></label>
    {num('notice',t('Advance notice (hours)','अग्रिम सूचना (घण्टा)'),0,8760)}
    {num('preparation',t('Preparation (minutes)','तयारी (मिनेट)'),0,525600)}
    {product?<>
      <Field name="point" label={t('Community pickup point','सामुदायिक सङ्कलन स्थान')} defaultValue={item.point}/>
      <Field name="instructions" label={t('Collection instructions','सङ्कलन निर्देशन')} defaultValue={item.instructions} maxLength={160}/>
    </>:<>
      {num('duration',t('Duration (minutes)','अवधि (मिनेट)'),1,1440,category==='stay'?1440:60)}
      {num('minimum',t('Minimum group size','न्यूनतम समूह आकार'),1)}
      {num('capacity',t('Maximum guests','अधिकतम अतिथि'),1)}
      {category==='stay'&&<>
        {num('rooms',t('Rooms','कोठा'),1,10000)}
        {num('beds',t('Beds','ओछ्यान'),1)}
        <Field name="occupancy" type="number" min="1" required={false} label={t('Verified occupancy per room, if known','प्रति कोठा पुष्टि गरिएको क्षमता')} defaultValue={item.occupancy||''}/>
      </>}
    </>}
  </Action>
}
