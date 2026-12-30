import {useAccount} from '../services/auth'
import {Status} from './Forms'
import ConnectionNotice from './ConnectionNotice'
import '../earnings.css'
export default function FinancialStatus({op}){
 const {t}=useAccount()
 return <>
 {op.data?.origin==='fictional'&&<p className="fin-demo">{t('Fictional demo · No money moved','नमुना विवरण · वास्तविक कारोबार छैन')}</p>}
 <ConnectionNotice op={op}/><Status data={op.data}/>
 </>
}
