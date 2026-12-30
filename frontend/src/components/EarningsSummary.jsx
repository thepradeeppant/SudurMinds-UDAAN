import {useAccount} from '../services/auth'
import {money} from '../services/planner'
import {labels} from '../services/finance'
export default function EarningsSummary({data,keys,numbers=false}){
 const {t}=useAccount()
 return <dl className="fin-grid">{keys.split(' ').map(k=><div key={k}><dt>{t(...labels[k])}</dt><dd>{numbers?data[k]||0:money(data[k]||0)}</dd></div>)}</dl>
}
