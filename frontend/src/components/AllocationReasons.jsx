import {useAccount} from '../services/auth'
import {reasons} from '../services/allocations'
export default function AllocationReasons({item}){
  const {t}=useAccount()
  return <details><summary>{t('Why these providers?','यी प्रदायक किन?')}</summary>
    <p>{t('Eligible offers match the agreed terms, date, specification and price. Earlier turns have priority after providers with no previous turn.','मिल्दो सर्त, मिति, मापदण्ड र मूल्य भएका प्रदायकमध्ये नयाँ र त्यसपछि पुरानो पालोलाई प्राथमिकता।')}</p>
    {item.choices.map((c,i)=><p key={i}>#{i+1} · {c.name} · {c.available} {t('available','उपलब्ध')} · {c.turn==null?t('First turn','पहिलो पालो'):t('Previous turn','अघिल्लो पालो')+' '+c.turn}</p>)}
    {item.excluded.map((x,i)=><p key={i}>{x.name} · {t(...reasons[x.reason])}</p>)}
  </details>
}
