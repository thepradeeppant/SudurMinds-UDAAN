import {useAccount} from '../services/auth'
import {Action,Field} from './Forms'

const types={reception:['Reception','स्वागत कक्ष'],entrance:['Entrance','प्रवेशद्वार'],parking:['Parking','पार्किङ'],
  collection:['Collection point','सङ्कलन केन्द्र'],hall:['Community hall','सामुदायिक भवन'],visitor:['Visitor centre','पर्यटक केन्द्र']}

export default function MeetingPointForm({path,point:p={}}){
  const {t}=useAccount()
  const flags={car_access:t('Car access','कार पहुँच'),taxi_access:t('Taxi access','ट्याक्सी पहुँच'),is_primary:t('Primary point','मुख्य स्थान')}
  function values(v){
    for(const k of Object.keys(flags))v[k]=v[k]==='on'
    for(const k of ['latitude','longitude','accuracy_metres','days'])v[k]=Number(v[k])
    if(p.version)v.version=p.version
    return v
  }
  return <Action path={path} method={p.version?'PATCH':'POST'} values={values} refresh label={t('Save draft','मस्यौदा राख्नुहोस्')}
    confirm={p.verification_status==='verified'?t('Editing removes this point from discovery until reviewed again. Continue?','सम्पादनपछि पुनः समीक्षा नभएसम्म यो स्थान लुक्छ। अगाडि बढ्ने?'):undefined}>
    <Field label={t('Public name in English','अङ्ग्रेजीमा सार्वजनिक नाम')} name="name_en" defaultValue={p.name_en}/>
    <Field label={t('Public name in Nepali','नेपालीमा सार्वजनिक नाम')} name="name_ne" defaultValue={p.name_ne}/>
    <label>{t('Meeting point type','भेट्ने स्थानको प्रकार')}
      <select name="point_type" defaultValue={p.point_type}>{Object.entries(types).map(([k,pair])=><option key={k} value={k}>{t(...pair)}</option>)}</select>
    </label>
    <Field type="number" label={t('Latitude','अक्षांश')} name="latitude" defaultValue={p.latitude} step=".00001" min="-90" max="90"/>
    <Field type="number" label={t('Longitude','देशान्तर')} name="longitude" defaultValue={p.longitude} step=".00001" min="-180" max="180"/>
    <Field type="number" label={t('Accuracy in metres','शुद्धता मिटरमा')} name="accuracy_metres" defaultValue={p.accuracy_metres} min="1" max="100000"/>
    <Field label={t('Public access notes','सार्वजनिक पहुँच विवरण')} name="access_notes" maxLength={250} defaultValue={p.access_notes}/>
    {Object.entries(flags).map(([name,label])=><label key={name}><input type="checkbox" name={name} defaultChecked={!!p[name]}/> {label}</label>)}
    <Field label={t('Private source reference','निजी स्रोत सङ्केत')} name="source_reference" defaultValue={p.source_reference}/>
    <Field label={t('Private consent reference','निजी सहमति सङ्केत')} name="consent_reference" defaultValue={p.consent_reference}/>
    <Field type="number" label={t('Authorized days from today (1–90)','आजदेखि अनुमति अवधि (१–९० दिन)')} name="days" min="1" max="90"/>
  </Action>
}
