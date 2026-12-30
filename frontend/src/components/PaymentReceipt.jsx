import {useAccount} from '../services/auth'
import {labels} from '../services/finance'
import {money} from '../services/planner'
import {dateTime} from '../services/marketplace'
export default function PaymentReceipt({event:e}){
 const {t,language}=useAccount()
 return <div className="fin-receipt"><div className="row"><strong>{t(...labels[e.kind])} · {money(e.share)}</strong>
 <span>{e.approved===null?t(...labels.pending):e.approved?t('Verified','प्रमाणित'):t('Rejected','अस्वीकृत')}</span></div>
 <small>{dateTime((e.verified||e.at)*1000,language)} · {t(...labels[e.method])} · {e.id.slice(0,8)}</small></div>
}
