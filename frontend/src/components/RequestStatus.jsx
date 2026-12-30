import {useAccount} from '../services/auth'
import {states} from '../services/bookings'
import WorkflowStatus from './WorkflowStatus'
import {dateTime} from '../services/marketplace'

export default function RequestStatus({part}){
  const {t,language}=useAccount()
  if(part.workflow)return <WorkflowStatus state={part.workflow}/>
  return <span className={'rq-state '+part.status}>{t(...states[part.status])}
    {part.hold_until&&<small> · {part.partial_hold?t('Partial hold','आंशिक रोक्का'):t('Temporary hold','अस्थायी रोक्का')} · {dateTime(part.hold_until*1000,language)} {t('Nepal time','नेपाल समय')}</small>}
  </span>
}
export function RequestNotice(){
  const {t}=useAccount()
  return <p className="rq-note">{t('Submitted means the community received your request. Awaiting allocation means terms are agreed. Temporary holds do not confirm a booking or charge you. Cancel for free before confirmation.','पेश भएको अनुरोध समुदायमा पुग्छ। बाँडफाँट बाँकी हुँदा सर्त मिलेको हुन्छ। अस्थायी रोक्काले बुकिङ पुष्टि वा भुक्तानी हुँदैन। पुष्टि अघि निःशुल्क रद्द गर्न सकिन्छ।')}</p>
}
