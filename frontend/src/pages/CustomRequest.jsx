import {useSearchParams} from 'react-router'
import {useResource} from '../services/auth'
import {Status} from '../components/Forms'
import RequestForm from '../components/RequestForm'

export default function CustomRequest({request}){
  const [params]=useSearchParams()
  const options=useResource('/requests/options')
  if(!options||options.failed)return <Status data={options}/>
  const initial=request?.draft||{kind:'group',community:params.get('community')||'',basis:'group',guests:1,start:600,end:960,items:[{category:'meal',title:'',unit:'meal',quantity:1}]}
  return <RequestForm {...{options,initial,request}}/>
}
