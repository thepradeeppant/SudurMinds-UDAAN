import {useAccount} from '../services/auth'
export default function CommunityRules({rules}){
  const {t}=useAccount()
  const photo={yes:t('Host allows photography. Ask people before taking their picture.','फोटो खिच्न मिल्छ। व्यक्तिको अनुमति लिनुहोस्।'),no:t('No photography','फोटो खिच्न मनाही')}
  return <section className="wf-rules">
    <h2>{t('Community and host guidelines','समुदाय र आयोजकका नियम')}</h2>
    {rules.filter((r,k)=>rules.findIndex(x=>x.title===r.title&&x.rules===r.rules&&x.etiquette===r.etiquette&&x.photography===r.photography)===k).map((r,j)=><div key={j}><strong>{r.title}</strong>
      {r.rules&&<p>{r.rules}</p>}{r.etiquette&&<p>{r.etiquette}</p>}
      <p>{photo[r.photography]||t('Ask before taking photos.','फोटो खिच्नुअघि सोध्नुहोस्।')}</p>
    </div>)}
    <p>{t('Accepting these rules gives no permission to photograph people.','नियम स्वीकार्दा व्यक्तिको फोटो खिच्ने अनुमति मिल्दैन।')}</p>
  </section>
}
