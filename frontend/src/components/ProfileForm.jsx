import {useAccount,useResource} from '../services/auth'
import {access,answer,details,scopeLabels,states,options,readContent} from '../services/marketplace'
import {Action,Field,Status} from './Forms'

export function ContentFields({item={},listing=false}){
  const {t}=useAccount()
  const value=item.content||{}
  const field=(name,label,props={})=><Field key={name} name={'c_'+name} label={label} required={false} maxLength={160} defaultValue={value[name]} {...props}/>
  return <>
    <label>{t('Main language','मुख्य भाषा')}<select name="c_language" defaultValue={value.language||'en'}>
      <option value="en">English</option><option value="ne">नेपाली</option>
    </select></label>
    {field('title',t('Public title','सार्वजनिक शीर्षक'),{required:true})}
    {field('description',t('Public description','सार्वजनिक विवरण'),{required:true,maxLength:1000})}
    <details><summary>{t('Second language (optional)','दोस्रो भाषा (वैकल्पिक)')}</summary>
      {field('alt_title',t('Translated title','अनुवादित शीर्षक'))}
      {field('alt_description',t('Translated description','अनुवादित विवरण'),{maxLength:1000})}
    </details>
    <details><summary>{t('Visitor information and host rules','आगन्तुक विवरण र नियम')}</summary>
      <p>{t('Share only approved information. Keep contacts and exact home locations private.','स्वीकृत विवरण मात्र राख्नुहोस्। सम्पर्क र घरको ठेगाना गोप्य राख्नुहोस्।')}</p>
      {Object.entries(details).slice(0,listing?undefined:6).map(([k,label])=>field(k,t(...label)))}
      {field('image',t('Approved local image ID','स्वीकृत तस्बिर सङ्केत'))}
      {field('image_alt',t('Image description','तस्बिर विवरण'))}
    </details>
    <details><summary>{t('Accessibility and facilities','पहुँच र सुविधा')}</summary>
      {Object.entries(access).slice(0,listing?undefined:4).map(([k,label])=><label key={k}>{t(...label)}
        <select name={'c_'+k} defaultValue={value[k]||'unknown'}>
          {options(answer,t).map(o=><option key={o.value} value={o.value}>{o.label}</option>)}
        </select>
      </label>)}
    </details>
  </>
}
export function Publication({item}){
  const {t}=useAccount()
  const path='/publication-permissions/'+item.public_id
  const version=item.version
  const ready=item.kind!=='listing'||item.slots?.length>0
  return <section>
    <strong>{t(...states[item.state])}</strong>
    {item.note&&<p>{item.note}</p>}
    {!!item.expires_at&&<p>{t('Permission until','अनुमति म्याद')} · {new Date(item.expires_at*1000).toLocaleDateString('en-CA',{timeZone:'Asia/Kathmandu'})}</p>}
    {!ready&&<p>{t('Add availability before submitting.','बुझाउनुअघि उपलब्धता राख्नुहोस्।')}</p>}
    {ready&&['draft','changes','unpublished','expired','withdrawn'].includes(item.state)&&<details>
      <summary>{t('Submit for review','समीक्षाका लागि पठाउनुहोस्')}</summary>
      <p>{t('Reference the current authorization for each field. Keep original documents offline.','हरेक विवरणको अनुमति सन्दर्भ राख्नुहोस्। मूल कागजात बाहिर सुरक्षित राख्नुहोस्।')}</p>
      <Action path={path+'/submit'} refresh label={t('Submit for review','समीक्षाका लागि पठाउनुहोस्')}
        values={v=>({version,days:Number(v.days),confirmed:v.confirmed==='on',authority:Object.fromEntries(item.required.map(k=>[k,v[k]]))})}>
        {item.required.map(k=><Field key={k} name={k} label={t(...scopeLabels[k])}/>)}
        <Field name="days" type="number" min={1} max={90} defaultValue={90} label={t('Authorized days (up to 90)','अनुमति दिन (बढीमा ९०)')}/>
        <label><input type="checkbox" required name="confirmed"/> {t('The people responsible confirmed this version and its public use.','जिम्मेवार व्यक्तिले यो संस्करण सार्वजनिक गर्न सहमति दिएका छन्।')}</label>
      </Action>
    </details>}
    {['pending','published'].includes(item.state)&&<Action path={path+'/unpublish'} label={t('Unpublish','अप्रकाशित गर्नुहोस्')} values={()=>({version})} refresh/>}
    {!['draft','withdrawn'].includes(item.state)&&<Action path={path+'/withdraw'} label={t('Withdraw consent','सहमति फिर्ता')} confirm={t('Remove from public view now?','अहिले सार्वजनिक दृश्यबाट हटाउने?')} values={()=>({version})} refresh/>}
  </section>
}
export default function ProfileForm({path}){
  const {t}=useAccount()
  const item=useResource(path)
  if(!item||item.failed)return <Status data={item}/>
  return <div key={item.version}>
    {item.public_id&&<Publication item={item}/>}
    {!['pending','suspended'].includes(item.state)&&<Action path={path} method="PUT" refresh label={t('Save profile draft','परिचय मस्यौदा राख्नुहोस्')}
      confirm={item.state==='published'&&t('Editing will hide this profile and its offerings until reviewed. Continue?','समीक्षासम्म परिचय र सेवा लुक्छन्। अघि बढ्ने?')}
      values={v=>({version:item.version,content:readContent(v)})}>
      <ContentFields item={item}/>
    </Action>}
  </div>
}
