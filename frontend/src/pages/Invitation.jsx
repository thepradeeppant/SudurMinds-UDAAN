import { Action, Field } from '../components/Forms'
import { useAccount } from '../services/auth'

export default function Invitation(){
  const {t}=useAccount()
  return <>
    <h1>{t('Accept invitation','निमन्त्रणा स्वीकार्नुहोस्')}</h1>
    <p>{t('Use the account that received the invitation. Provider access needs local verification.','निमन्त्रणा पाएको खाता प्रयोग गर्नुहोस्। सेवा प्रदायकलाई स्थानीय प्रमाणीकरण चाहिन्छ।')}</p>
    <Action path="/invitations/accept" label={t('Accept invitation','स्वीकार गर्नुहोस्')} refresh>
      <Field name="code" autoComplete="one-time-code" label={t('Invitation code','निमन्त्रणा कोड')}/>
    </Action>
  </>
}
