import { Action, Field, Status } from '../components/Forms'
import { useAccount, useResource } from '../services/auth'

export default function Memberships(){
  const {t,user,language}=useAccount()
  const data=useResource('/communities')
  const states={active:t('Active','सक्रिय'),pending:t('Pending','विचाराधीन'),suspended:t('Suspended','निलम्बित')}
  return <>
    <h1>{t('Memberships','सदस्यता')}</h1>
    <p>{t('Traveller','यात्रु')}</p>
    {user.memberships.map(m=><p key={m.public_id}>{m['name_'+language]} · {m.role==='provider'?t('Provider','सेवा प्रदायक'):t('Coordinator','संयोजक')} · {states[m.status]}</p>)}
    <h2>{t('Apply as a provider','सेवा प्रदायक बन्न आवेदन दिनुहोस्')}</h2>
    <Status data={data}/>
    {data?.communities?.length===0 && <p>{t('No communities are open for applications yet.','अहिले कुनै समुदायमा आवेदन खुलेको छैन।')}</p>}
    {!!data?.communities?.length && <Action path="/providers/apply" label={t('Submit application','आवेदन पठाउनुहोस्')} values={v=>({...v,consent:v.consent==='on'})} refresh>
      <label>{t('Community','समुदाय')}<select name="community">{data.communities.map(c=><option key={c.public_id} value={c.public_id}>{c['name_'+language]}</option>)}</select></label>
      <Field label={t('Provider name','प्रदायकको नाम')} name="display_name"/>
      <label><input type="checkbox" name="consent" required/> {t('I agree to local verification of this profile.','म स्थानीय प्रमाणीकरणमा सहमत छु।')}</label>
    </Action>}
  </>
}
