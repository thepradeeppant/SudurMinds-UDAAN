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
    if(product)Object.assign(offer,{point:v.point,instructions:v.instructions})
    return edit?{offer,version:item.version}:offer
  }
  return <Action path={path} method={edit?'PATCH':'POST'} label={t('Save draft','मस्यौदा राख्नुहोस्')} values={values} refresh
    confirm={item.state==='published'&&t('Editing will hide this listing until reviewed. Continue?','समीक्षासम्म यो सूची लुक्छ। अघि बढ्ने?')}>
    <label>{t('Category','वर्ग')}<select name="category" disabled={edit} value={category} onChange={e=>setCategory(e.target.value)}>
      {options(categories,t).map(o=><option value={o.value} key={o.value}>{o.label}</option>)}
    </select></label>
    <ContentFields item={item} listing/>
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
      </>}
    </>}
  </Action>
}
