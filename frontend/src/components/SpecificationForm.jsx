import {useState} from 'react'
import {useAccount} from '../services/auth'
import {categories,units,labels} from '../services/marketplace'
import {Action,Field} from './Forms'

export default function SpecificationForm({path,points,item}){
  const {t}=useAccount()
  const [cat,set]=useState(item?.category||'meal')
  const fields={quality:t('Quality','गुणस्तर'),requirements:t('Requirements and access','आवश्यकता र पहुँच'),location:t('Service location','सेवा स्थान'),
    ...cat==='product'?{material:t('Material','सामग्री'),size:t('Size','आकार'),variant:t('Variant','प्रकार')}:{},
    ...cat==='meal'?{diet:t('Diet','खाना'),menu:t('Menu','परिकार'),allergens:t('Allergens','एलर्जी गराउने तत्व')}:{}}
  const required=cat==='product'?['quality']:cat==='meal'?['location','menu','diet','allergens']:[]
  return <Action path={path} method={item?'PATCH':'POST'} label={t('Submit for review','समीक्षाका लागि पठाउनुहोस्')} values={v=>({...v,version:item?.version})} refresh>
    <Field name="name" label={t('Specification name','मापदण्डको नाम')} defaultValue={item?.name}/>
    <label>{t('Category','वर्ग')}<select name="category" value={cat} onChange={e=>set(e.target.value)}>
      {Object.entries(categories).map(([k,v])=><option key={k} value={k}>{t(...v)}</option>)}
    </select></label>
    <label>{t('Price unit','मूल्य एकाइ')}<select key={cat} name="unit" defaultValue={item?.unit}>
      {units[cat].map(k=><option key={k} value={k}>{t(...labels[k])}</option>)}
    </select></label>
    {cat==='product'&&<label>{t('Approved pickup','स्वीकृत सङ्कलन स्थान')}<select required name="pickup" defaultValue={item?.attributes.pickup}>
      <option value="">—</option>{Object.entries(points).map(([k,v])=><option key={k} value={k}>{v}</option>)}
    </select></label>}
    {Object.entries(fields).map(([k,v])=><Field key={k} name={k} label={v+(required.includes(k)?' *':'')} maxLength={160} required={required.includes(k)} defaultValue={item?.attributes[k]}/>)}
  </Action>
}
