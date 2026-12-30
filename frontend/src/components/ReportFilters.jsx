import {useAccount} from '../services/auth'
import {categories} from '../services/marketplace'
import {month} from '../services/earnings'
import {fields} from '../services/finance'
export default function ReportFilters({filters,set,data}){
 const {t}=useAccount()
 return <form className="fin-filters" onSubmit={e=>{e.preventDefault();set(fields(e.currentTarget))}}>
 <label>{t('From','देखि')}<input required type="date" name="from" defaultValue={filters.from}/></label>
 <label>{t('Through','सम्म')}<input required type="date" name="to" defaultValue={filters.to}/></label>
 <label>{t('Category','वर्ग')}<select name="category" defaultValue={filters.category}><option value="">{t('All','सबै')}</option>{Object.entries(categories).map(([k,v])=><option key={k} value={k}>{t(...v)}</option>)}</select></label>
 <label>{t('Provider','प्रदायक')}<select name="provider_key" defaultValue={filters.provider_key}><option value="">{t('All','सबै')}</option>{[...new Map(data.items.map(i=>[i.provider_key,i.name]))].map(([id,n])=><option key={id} value={id}>{n}</option>)}</select></label>
 <div className="row"><button className="primary">{t('Apply','लागू')}</button>
 {[false,true].map(p=><button type="button" className="text-link" key={String(p)} onClick={()=>set(month(p))}>{p?t('Previous month','अघिल्लो महिना'):t('This month','यो महिना')}</button>)}</div>
 </form>
}
