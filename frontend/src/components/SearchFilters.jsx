import {useAccount} from '../services/auth'
import {categories,labels,access,options,local} from '../services/marketplace'

export default function SearchFilters({params,apply,communities}){
  const {t,language}=useAccount()
  const field=(key,label,extra={})=><label>{label}<input defaultValue={params.get(key)||''} name={key} {...extra}/></label>
  function select(key,label,values){
    return <label>{label}<select name={key} defaultValue={params.get(key)||''}>
      <option value="">{t('All','सबै')}</option>
      {values.map(o=><option key={o.value} value={o.value}>{o.label}</option>)}
    </select></label>
  }
  return <form className="filters" role="search" onSubmit={e=>{
    e.preventDefault()
    apply(Object.fromEntries([...new FormData(e.currentTarget)].filter(([,v])=>v.trim())))
  }}>
    <div className="find">
      {field('q',t('Search experiences, hosts or places','अनुभव, प्रदायक वा ठाउँ खोज्नुहोस्'),{type:'search', placeholder:t('Try bamboo, lunch or a village name','बाँस, खाना वा गाउँको नाम')})}
      {select('community',t('Community','समुदाय'),communities.map(c=>({value:c.public_id,label:local(c,language).title})))}
      {select('category',t('Category','वर्ग'),options(categories,t))}
      <button className="primary">
        <svg width="19" height="19" viewBox="0 0 24 24" stroke="currentColor" strokeWidth="2" fill="none" strokeLinecap="round" aria-hidden="true">
          <circle cx="10" cy="10" r="7"/><path d="m15 15 6 6"/>
        </svg>
        {t('Search','खोज्नुहोस्')}
      </button>
    </div>
    <details open={['min','max','unit','date','group','access','language','available','sort'].some(k=>params.has(k))}>
      <summary>{t('More filters and sorting','थप फिल्टर र क्रम')}</summary>
      <div className="filter-grid">
        {field('date',t('Visit date','भ्रमण मिति'),{type:'date'})}
        {field('group',t('Group size','समूहको आकार'),{type:'number',min:1})}
        {field('min',t('Minimum NPR','न्यूनतम रु'),{type:'number',min:0,step:0.01})}
        {field('max',t('Maximum NPR','अधिकतम रु'),{type:'number',min:0,step:0.01})}
        {select('unit',t('Price unit','मूल्य एकाइ'),options(labels,t))}
        {select('access',t('Access and facilities','पहुँच र सुविधा'),options(access,t))}
        {field('language',t('Language spoken','बोलिने भाषा'))}
        <label>{t('Sort by','क्रम')}<select name="sort" defaultValue={params.get('sort')||''}>
          <option value="">{t('Relevance','सान्दर्भिकता')}</option>
          <option value="name">{t('Name','नाम')}</option><option value="price">{t('Price by unit','एकाइअनुसार मूल्य')}</option>
        </select></label>
        <label><input type="checkbox" name="available" value="yes" defaultChecked={params.has('available')}/> {t('Available only','उपलब्ध मात्र')}</label>
      </div>
      <button className="secondary">{t('Apply filters','फिल्टर लागू गर्नुहोस्')}</button>
    </details>
  </form>
}
