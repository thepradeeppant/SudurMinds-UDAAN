import {useState} from 'react'
import {NavLink,useLocation} from 'react-router'
import {useAccount} from '../services/auth'
import {links,month} from '../services/earnings'
import {query} from '../services/impactReports'
import {money} from '../services/planner'
import {useTasks} from '../services/workflows'
import FinancialStatus from '../components/FinancialStatus'
import EarningsSummary from '../components/EarningsSummary'
import ProviderDistribution from '../components/ProviderDistribution'
import RevenueChart from '../components/RevenueChart'
import ReportFilters from '../components/ReportFilters'
import ReconciliationSummary from '../components/ReconciliationSummary'
import ReportExport from '../components/ReportExport'
import HouseholdLink from '../components/HouseholdLink'
import CommunityImpact from './CommunityImpact'
import ProviderSettlements from './ProviderSettlements'
import FinancialCorrections from './FinancialCorrections'
import PaymentVerification from './PaymentVerification'

export default function EarningsDashboard(){
 const {user,t,language}=useAccount()
 const places=user.memberships.filter(m=>m.role==='coordinator'&&m.status==='active')
 const [community,choose]=useState(places[0]?.community)
 const [filters,set]=useState(()=>month())
 const search=query({community,...filters})
 const op=useTasks('/coordinator/earnings?'+search)
 const page=useLocation().pathname.split('/').at(-1)
 const d=op.data
 const overview=['earnings','impact'].includes(page)
 const publish=(action,id)=>op.act('/coordinator/impact/publication',{community,action,id,from:filters.from,to:filters.to},undefined,'POST',true)
 return <div className="wf rq fin">
  <div className="row"><h1>{t('Earnings & impact','आम्दानी र प्रभाव')}</h1>
  <label>{t('Community','समुदाय')}<select value={community} onChange={e=>{choose(e.target.value);set(month())}}>{places.map(m=><option key={m.community} value={m.community}>{language==='ne'?m.name_ne:m.name_en}</option>)}</select></label></div>
  <nav aria-label={t('Earnings reports','आर्थिक प्रतिवेदन')} className="fin-tabs">{links.filter(([k])=>k!=='imports'||user.rehearsal).map(([k,en,ne])=><NavLink key={k} to={'/coordinator/'+k}>{t(en,ne)}</NavLink>)}</nav>
  <FinancialStatus op={op}/>
  {d?.failed&&<button className="secondary" onClick={()=>set(month())}>{t('Reset dates','मिति सच्याउनुहोस्')}</button>}
  {d?.metrics&&<>
   {overview?<><ReportFilters key={search} filters={filters} set={set} data={d}/>
   <p className="eyebrow">{d.from} – {d.to} · {t('Nepal time','नेपाल समय')}</p>
   <EarningsSummary data={d.metrics} keys="net received"/>
   <p>{d.previous?t('Previous month','अघिल्लो महिना')+' · '+money(d.previous.net||0):t('No previous month to compare.','तुलना गर्न अघिल्लो महिनाको तथ्याङ्क छैन।')}</p>
   {page==='impact'?<><CommunityImpact data={d}/><HouseholdLink key={community} community={community}/></>:<>
    <EarningsSummary data={d.metrics} keys="quoted confirmed completed gross refunded reversed under_review"/>
    {d.estimates?.quoted>0&&<section className="wf-card">
     <h2>{t('Open requests · projected only','खुला अनुरोध · अनुमान मात्र')}</h2>
     <p>{t('All dates, before fees. Confirmed work is included in the quoted amount.','सबै मिति, शुल्क बाहेक। प्रस्तावित रकममा पुष्टि भएको काम पनि पर्छ।')}</p>
     <EarningsSummary data={d.estimates} keys="quoted confirmed"/>
    </section>}
    <p>{t('Average per paid order','प्रति भुक्तानी भएको अर्डर औसत')} · {d.average==null?'—':money(d.average)}</p>
    {d.details.length?<><RevenueChart data={d.categories}/><ProviderDistribution data={d}/></>:<p>{t('No activity in this period.','यो अवधिमा कारोबार छैन।')}</p>}
    <ReconciliationSummary data={d}/>
    <details><summary>{t('Reconcile individual records','व्यक्तिगत हिसाब जाँच्नुहोस्')}</summary>
    {d.details.map((x,j)=><p key={j}>{x.reference} · {x.provider} · {money(x.net)} / {money(x.received)}</p>)}</details>
   </>}
   <details><summary>{t('How the numbers work','गणना विधि')}</summary>
    <p>{t('Quote and confirmation values cover fulfilled shares only. Completion uses actual quantities. Revenue uses verification dates less refunds and reversals. Provider receipts count direct payments and distributions once. Open disputes, unrelated fees and external expenses are excluded. Average uses net revenue divided by orders paid in this period.','प्रस्ताव र पुष्टि सम्पन्न हिस्साका हुन्। वास्तविक परिमाणबाट सम्पन्न मूल्य र प्रमाणित मितिबाट फिर्ता घटाई आम्दानी गणना हुन्छ। प्रत्यक्ष भुक्तानी र वितरण एक पटक गनिन्छ। विवाद, शुल्क र बाह्य खर्च समावेश हुँदैनन्। खुद रकमलाई भुक्तानी भएका अर्डरले भाग गर्दा औसत आउँछ।')}</p>
   </details>
   <ReportExport op={op} query={search} key={'export'+search}/>
   {d.publication&&<details><summary>{t('Review public summary','सार्वजनिक सारांश समीक्षा')}</summary>
    <button className="secondary" onClick={()=>publish('propose')}>{t('Propose full calendar month','पूरा महिनाको प्रस्ताव')}</button>
    {d.publications.map(x=><div key={x.id}>{x.period} · {x.state} {x.state==='pending'&&<button onClick={()=>publish('approve',x.id)}>{t('Approve','स्वीकृत')}</button>}{x.state!=='withdrawn'&&<button onClick={()=>publish('withdraw',x.id)}>{t('Withdraw','हटाउनुहोस्')}</button>}</div>)}</details>}
   </>:<>
    <PaymentVerification refresh={op.reload}/>
    {page==='corrections'?<FinancialCorrections op={op}/>:<ProviderSettlements op={op} settlements={page==='settlements'}/>}
   </>}
  </>}
 </div>
}
