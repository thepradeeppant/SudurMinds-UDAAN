import {useAccount} from '../services/auth'
import {tripPath} from '../services/workflows'
export default function Reconfirmation({op,local}){
  const {t}=useAccount()
  return local?<p className="rq-note">{t('Follow up with the traveller. The booking is still active.','यात्रीसँग पुनः सम्पर्क गर्नुहोस्। बुकिङ सक्रिय छ।')}</p>:
    <button disabled={op.busy} className="primary" onClick={()=>op.act(tripPath(op.data.part_id)+'/reconfirm')}>{t('Reconfirm my visit','भ्रमण पुनः पुष्टि')}</button>
}
