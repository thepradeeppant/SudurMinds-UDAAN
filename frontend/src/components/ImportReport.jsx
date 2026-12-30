import {useAccount} from '../services/auth'
import {reviewPath} from '../services/pilotImports'
import {Field} from './Forms'
export default function ImportReport({op,record:r,payload}){
 const {t}=useAccount()
 const actions=r.own&&r.state==='preview'?['attested']:!r.own&&r.state==='attested'?['approved','rejected']:[]
 const words={attested:t('Record partner check','साझेदार जाँच'),approved:t('Approve draft import','मस्यौदा स्वीकृत'),rejected:t('Reject','अस्वीकार')}
 return <section className="wf-card">
 <h2>{t('Batch','समूह')} {r.id.slice(0,8)} · {r.state}</h2>
 <p>{t('Rows','पङ्क्ति')} {r.rows} · {t('Issues','समस्या')} {r.invalid} · {t('Duplicates','दोहोरो')} {r.duplicates} · {t('Similar titles','मिल्दो शीर्षक')} {r.similar}</p>
 <p>{t('Fictional · Real partner unverified · Publication disabled','नमुना · वास्तविक साझेदार अप्रमाणित · प्रकाशन बन्द')}</p>
 {r.issues.map(([line,problem],j)=><p key={j}>{line} · {problem}</p>)}
 {actions.length>0&&<form onSubmit={e=>{e.preventDefault();op.act(reviewPath(r.id),{decision:e.nativeEvent.submitter.value,evidence:e.currentTarget.elements.evidence.value},undefined,'POST',true)}}>
 <label><input required type="checkbox"/> {t('Checked source, consent, price, capacity, public location, duplicate warnings and privacy.','स्रोत, सहमति, मूल्य, क्षमता, सार्वजनिक स्थान, दोहोरो र गोपनीयता जाँचियो।')}</label>
 <Field name="evidence" label={t('Review reference','समीक्षा सन्दर्भ')}/>
 {actions.map(k=><button key={k} value={k} className="secondary" disabled={op.busy}>{words[k]}</button>)}</form>}
 {r.own&&r.state==='approved'&&payload&&<button className="primary" disabled={op.busy} onClick={()=>op.act('/pilot-imports/'+r.id+'/confirm',payload,undefined,'POST',true)}>{t('Create unpublished drafts','अप्रकाशित मस्यौदा बनाउनुहोस्')}</button>}
 </section>
}
