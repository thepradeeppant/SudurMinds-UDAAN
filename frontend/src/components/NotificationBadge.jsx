import {Link,useLocation} from 'react-router'
import {useEffect,useState} from 'react'
import {useAccount,useResource} from '../services/auth'

export default function NotificationBadge(){
  const {t}=useAccount()
  const {pathname}=useLocation()
  const [revision,refresh]=useState(0)
  useEffect(()=>{
    const sync=()=>refresh(x=>x+1)
    window.addEventListener('workflow-update',sync)
    return ()=>window.removeEventListener('workflow-update',sync)
  },[])
  const data=useResource('/notifications?poll=1&change='+revision+'&view='+encodeURIComponent(pathname.split('/')[1]))
  return <Link to="/notifications">{t('Updates','सूचना')}{!!data?.unread&&<span className="rq-badge">{data.unread}</span>}</Link>
}
