import {useParams} from 'react-router'
import {useAccount,useResource} from '../services/auth'
import {specPath,canConfigure} from '../services/rotation'
import {money,categories,labels} from '../services/marketplace'
import {Action,Field,Status} from '../components/Forms'
import SpecificationForm from '../components/SpecificationForm'

export default function OfferingSpecifications(){
  const {id}=useParams()
  const {user,t}=useAccount()
  const local=canConfigure(user,id)
  const path=specPath(id)
  const d=useResource(path)
  if(!d||d.failed)return <Status data={d}/>
  const states={approved:t('Approved','स्वीकृत'),pending:t('Pending review','समीक्षामा'),rejected:t('Rejected','अस्वीकृत')}
  return <div className="rq allocation">
    <h1>{t('Offering specifications','सेवा मापदण्ड')}</h1>
    <p>{t('Agree on equivalent services or products before combining supply. Another reviewer must approve each specification.','आपूर्ति जोड्नुअघि समान सेवा वा उत्पादनमा सहमत हुनुहोस्। अर्को समीक्षकको स्वीकृति चाहिन्छ।')}</p>
    {local&&<details><summary>{t('New specification','नयाँ मापदण्ड')}</summary><SpecificationForm path={path} points={d.points}/></details>}
    {d.items.map(s=><section className="rq-box" key={s.id}>
      <h2>{s.name} · {states[s.state]}</h2>
      <p>{t(...categories[s.category])} · {t(...labels[s.unit])}</p>
      {Object.entries(s.attributes).filter(([,v])=>v).map(([k,v])=><p key={k}>{k} · {k==='pickup'?d.points[v]||'—':v}</p>)}
      {s.independent&&s.state==='pending'&&[true,false].map(approve=><Action key={String(approve)} path={'/specifications/'+s.id+'/review'} label={approve?t('Approve','स्वीकार'):t('Reject','अस्वीकार')} values={()=>({version:s.version,approve})} refresh/>)}
      {local&&s.state!=='approved'&&<details><summary>{t('Edit','सच्याउनुहोस्')}</summary><SpecificationForm path={'/specifications/'+s.id} item={s} points={d.points}/></details>}
    </section>)}
    {local&&<h2>{t('Match published listings','प्रकाशित सूची मिलाउनुहोस्')}</h2>}
    {d.listings.map(x=>{
      const options=d.items.filter(s=>s.state==='approved'&&s.category===x.category&&s.unit===x.unit)
      return <details key={x.id}><summary>{x.provider} · {x.title} · {money(x,t)}</summary>
        {x.place&&<p>{x.place}</p>}
        {options.length?<Action path={'/listings/'+x.id+'/specification'} label={t('Link listing','सूची जोड्नुहोस्')} refresh
          values={v=>({version:x.version,specification:v.specification,minimum:+v.minimum,increment:+v.increment,checked:true})}>
          <label>{t('Specification','मापदण्ड')}<select required name="specification" defaultValue={x.specification||''}>
            <option value="">—</option>{options.map(s=><option value={s.id} key={s.id}>{s.name}</option>)}
          </select></label>
          {['kg','100g'].includes(x.unit)&&<p>{t('Enter amounts in grams.','ग्राममा लेख्नुहोस्।')}</p>}
          <Field name="minimum" type="number" min={1} defaultValue={x.minimum||1} label={t('Minimum share','न्यूनतम भाग')}/>
          <Field name="increment" type="number" min={1} defaultValue={x.increment||1} label={t('Quantity step','परिमाण अन्तर')}/>
          <label><input required type="checkbox"/> {t('I verified the specification, pickup, dietary and access requirements with this provider.','मैले प्रदायकसँग मापदण्ड, सङ्कलन, खानपान र पहुँच जाँचें।')}</label>
        </Action>:<p>{t('No approved match','स्वीकृत मापदण्ड छैन')}</p>}
      </details>
    })}
  </div>
}
