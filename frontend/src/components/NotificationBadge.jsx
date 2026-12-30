import {Link,useLocation} from 'react-router'
import {useAccount,useResource} from '../services/auth'

export default function NotificationBadge(){
  const {t}=useAccount()
  const {pathname}=useLocation()
  const data=useResource('/notifications?view='+encodeURIComponent(pathname.split('/')[1]))
  return <Link to="/notifications">{t('Updates','सूचना')}{!!data?.unread&&<span className="rq-badge">{data.unread}</span>}</Link>
}
