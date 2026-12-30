import {useAccount} from '../services/auth'
import {useTasks} from '../services/workflows'
import ImportReport from '../components/ImportReport'
import FinancialStatus from '../components/FinancialStatus'
export default function ImportApproval(){
 const {t}=useAccount()
 const op=useTasks('/pilot-imports')
 return <div className="wf rq fin"><h1>{t('Import approvals','आयात स्वीकृति')}</h1>
 <FinancialStatus op={op}/>{op.data?.batches?.map(r=><ImportReport key={r.id} op={op} record={r}/>)}</div>
}
