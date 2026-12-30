import {useAccount} from '../services/auth'
import {states} from '../services/bookings'

export default function RequestStatus({part}){
  const {t}=useAccount()
  return <span className={'rq-state '+part.status}>{t(...states[part.status])}</span>
}
export function RequestNotice(){
  const {t}=useAccount()
  return <p className="rq-note">{t('Submitted means the community received your request. Awaiting allocation means terms are agreed. Nothing is confirmed, held or charged. Cancel for free before confirmation.','पेश भएको अनुरोध समुदायमा पुग्छ। बाँडफाँट बाँकी हुँदा सर्त मिलेको हुन्छ। बुकिङ पुष्टि, मौज्दात रोक्का वा भुक्तानी भएको छैन। पुष्टि अघि निःशुल्क रद्द गर्न सकिन्छ।')}</p>
}
