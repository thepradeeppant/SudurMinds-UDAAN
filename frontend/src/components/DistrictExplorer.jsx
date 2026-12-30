import {useState} from 'react'
import {useAccount} from '../services/auth'
import DestinationCard from './DestinationCard'

const districts={Kailali:'कैलाली',Kanchanpur:'कञ्चनपुर',Dadeldhura:'डडेलधुरा',Baitadi:'बैतडी',Darchula:'दार्चुला',Doti:'डोटी',Bajhang:'बझाङ',Achham:'अछाम',Bajura:'बाजुरा'}
const trips=[
 ['Dhangadhi','Ghodaghodi Lake'],['Mahendranagar','Dodhara Chandani suspension bridge'],
 ['Attariya','Amargadhi Fort'],['Amargadhi','Patan'],['Patan','Darchula Khalanga'],
 ['Dipayal','Jhigrana'],['Sunkuda','Chainpur'],['Sanfebagar','Ramaroshan lake area'],['Martadi','Kolti'],
 ['Dhangadhi','Shuklaphanta National Park area'],['Lamki Chuha','Tikapur'],['Dhangadhi','Chisapani'],
 ['Amargadhi','Dipayal'],['Patan','Gokuleshwar'],['Silgadhi','Sanfebagar'],['Sanfebagar','Martadi'],
 ['Gokuleshwar','Darchula Khalanga'],['Sanfebagar','Mangalsen']
]
const normalize=s=>s.normalize('NFC').toLowerCase().replace(/[\s.,-]/g,'')
export default function DistrictExplorer({places,change,form,run}){
 const {t,language}=useAccount()
 const [district,select]=useState('')
 const [query,set]=useState('')
 const [count,show]=useState(6)
 const [picked,pick]=useState('0')
 const results=places.filter(p=>(!district||district===p.district)&&
   (query.trim()?[p.name_en,p.name_ne,p.district,districts[p.district],...p.aliases].some(x=>normalize(x).includes(normalize(query))):district||p.featured))
 const routes=trips.map(([a,b])=>[a,b].map(n=>places.find(p=>p.name_en===n))).filter(pair=>pair.every(Boolean))
 function choose(value){
   change(value)
   document.querySelector('.journey-form select')?.focus()
 }
 return <section className="area-guide" aria-label={t('District guide','जिल्ला परिचय')}>
 <div className="area-banner">
 <div>
 <p className="eyebrow">{t('9 districts','९ जिल्ला')} · {places.length} {t('places','स्थान')}</p>
 <h2>{t('Where will you stop?','कहाँ रोकिनुहुन्छ?')}</h2>
 <p>{t('Pick a journey or search for a town, lake or landmark. Routes end at nearby mapped road points.','यात्रा छान्नुहोस् वा बजार, ताल वा दर्शनीय स्थल खोज्नुहोस्। मार्ग नजिकको सडक बिन्दुमा टुङ्गिन्छ।')}</p>
 {!!routes.length&&<div className="area-preset">
 <label>{t('Suggested drives','सुझाव गरिएका यात्रा')}<select value={picked} onChange={e=>pick(e.target.value)}>
 {routes.map((pair,i)=><option key={i} value={i}>{pair.map(p=>p['name_'+language]).join(' → ')}</option>)}
 </select></label>
 <button type="button" className="primary" onClick={()=>{
   const [a,b]=routes[Number(picked)]||routes[0]
   const patch={origin:a.public_id,destination:b.public_id,selected:[]}
   change(patch)
   run({...form,...patch},'search')
 }}>{t('Preview drive','यात्रा हेर्नुहोस्')} →</button></div>}
 </div>
 <figure><img width="960" height="640" src="/ghodaghodi.jpg" alt={t('Ghodaghodi Lake in Kailali','कैलालीको घोडाघोडी ताल')}/>
 <figcaption><a href="https://commons.wikimedia.org/wiki/File:Ghoda_ghodi_lake,_Kailali.JPG">Ghodaghodi · Gagan Raj Rai</a> · <a href="https://creativecommons.org/licenses/by-sa/3.0/">CC BY-SA 3.0</a></figcaption></figure>
 </div>
 <details><summary>{t('Explore all districts','सबै जिल्ला हेर्नुहोस्')} · {places.filter(p=>p.featured).length} {t('highlights','मुख्य स्थान')}</summary>
 <div className="area-filters">
 <label>{t('Find a place','स्थान खोज्नुहोस्')}<input type="search" value={query} placeholder="Dhangadhi, साँफेबगर…" onChange={e=>{set(e.target.value);show(6)}}/></label>
 <label>{t('District','जिल्ला')}<select value={district} onChange={e=>{select(e.target.value);show(6)}}>
 <option value="">{t('All districts','सबै जिल्ला')}</option>
 {Object.entries(districts).map(([d,ne])=><option key={d} value={d}>{t(d,ne)}</option>)}</select></label>
 </div>
 <p role="status">{results.length} {t('matching places','मिल्ने स्थान')}</p>
 <div className="area-cards">{results.slice(0,count).map(p=><DestinationCard key={p.public_id} p={p} choose={choose}/>)}</div>
 {results.length>count&&<button className="secondary" onClick={()=>show(count+6)}>{t('Show more','थप देखाउनुहोस्')}</button>}
 </details>
 <small><a href="https://www.openstreetmap.org/copyright">© OpenStreetMap contributors</a> · <a href="https://opendatacommons.org/licenses/odbl/1-0/">ODbL</a> · {t('Offline road model · 29 Dec 2026. Check terrain, closures and walking access locally.','अफलाइन सडक नमुना · २९ डिसेम्बर २०२६। भूभाग, सडक बन्द र पैदल पहुँचबारे स्थानीय रूपमा बुझ्नुहोस्।')}</small>
 </section>
}
