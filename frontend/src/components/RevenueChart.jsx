import {useAccount} from '../services/auth'
import {categories} from '../services/marketplace'
import {byAmount} from '../services/impactReports'
import {money} from '../services/planner'
export default function RevenueChart({data}){
 const {t}=useAccount()
 const max=Math.max(1,...Object.values(data).map(Math.abs))
 return <table><caption>{t('Revenue by category','वर्ग अनुसार आम्दानी')}</caption>
 <tbody>{byAmount(data).map(([k,v])=><tr key={k}><th scope="row">{t(...categories[k])}</th><td className="fin-bar"><span style={{width:Math.abs(v)*100/max+'%',background:v<0?'#9b422a':undefined}}/></td><td>{money(v)}</td></tr>)}</tbody></table>
}
