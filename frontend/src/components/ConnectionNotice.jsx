import {useAccount} from '../services/auth'
export default function ConnectionNotice({op}){
  const {t}=useAccount()
  return <div className="wf-sync">
    {op.offline&&<p role="alert">{t('Connection interrupted. Check the latest status before continuing.','जडान टुट्यो। अघि बढ्नुअघि अवस्था जाँच्नुहोस्।')}</p>}
    {op.error&&<p role="alert">{op.error}</p>}
    <button type="button" className="text-link" disabled={op.busy} onClick={op.reload}>{t('Refresh','ताजा गर्नुहोस्')} ↻</button>
    <span role="status">{op.busy?t('Saving…','सुरक्षित हुँदैछ…'):''}</span>
  </div>
}
