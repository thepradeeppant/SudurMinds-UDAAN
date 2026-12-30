import {useAccount} from '../services/auth'
import {money} from '../services/planner'
export default function ProviderDistribution({data}){
 const {t}=useAccount()
 return <table><caption>{t('Provider distribution','प्रदायक वितरण')}</caption>
 <thead><tr><th>{t('Provider','प्रदायक')}</th><th>{t('Local revenue','आम्दानी')}</th><th>{t('Received','प्राप्त')}</th></tr></thead>
 <tbody>{data.providers.map((p,j)=><tr key={j}><th scope="row">{p.name}</th><td>{money(p.net)}</td><td>{money(p.received)}</td></tr>)}</tbody></table>
}
