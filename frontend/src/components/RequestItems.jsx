import {useAccount} from '../services/auth'
import {categories,labels,units} from '../services/marketplace'
import {scaled} from '../services/quotations'

export default function RequestItems({items,change}){
  const {t}=useAccount()
  return <>
    <p>{t('Describe what the community could provide together. Capacity is unverified and nobody is assigned.','समुदायले मिलेर उपलब्ध गराउन सक्ने वस्तु वा सेवा लेख्नुहोस्। क्षमता जाँच र जिम्मेवारी तोक्न बाँकी छ।')}</p>
    {items.map((x,i)=>{
      const set=data=>change(items.map((row,n)=>n===i?{...row,...data}:row))
      return <fieldset key={i} className="rq-box">
        <legend>{t('Item','वस्तु')} {i+1}</legend>
        <label>{t('Service or product','सेवा वा उत्पादन')}<input required maxLength={100} value={x.title} onChange={e=>set({title:e.target.value})}/></label>
        <div className="rq-grid">
          <label>{t('Category','प्रकार')}<select value={x.category} onChange={e=>set({category:e.target.value,unit:units[e.target.value][0]})}>{Object.entries(categories).map(([k,v])=><option key={k} value={k}>{t(...v)}</option>)}</select></label>
          <label>{t('Price unit','मूल्य एकाइ')}<select value={x.unit} onChange={e=>set({unit:e.target.value})}>{units[x.category].map(k=><option key={k} value={k}>{t(...labels[k])}</option>)}</select></label>
          <label>{scaled(x.unit)>1?t('Weight (g)','तौल (ग्राम)'):t('Quantity','परिमाण')}<input type="number" required min="1" max="1000000" value={x.quantity||''} onChange={e=>set({quantity:Number(e.target.value)})}/></label>
        </div>
        {items.length>1&&<button type="button" className="text-link" onClick={()=>change(items.filter((_,n)=>n!==i))}>{t('Remove item','वस्तु हटाउनुहोस्')}</button>}
      </fieldset>
    })}
    {items.length<32&&<button type="button" className="secondary" onClick={()=>change([...items,{category:'product',title:'',unit:'piece',quantity:1}])}>＋ {t('Add item','वस्तु थप्नुहोस्')}</button>}
  </>
}
