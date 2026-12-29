import {useParams} from 'react-router'
import {useAccount} from '../services/auth'
import ProfileForm from '../components/ProfileForm'
export default function ManageCommunity(){
  const {id}=useParams()
  const {t}=useAccount()
  return <><h1>{t('Community profile','समुदाय परिचय')}</h1><ProfileForm path={'/communities/'+id+'/profile'}/></>
}
