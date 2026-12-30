import {useAccount} from '../services/auth'
import {labels} from '../services/marketplace'
export default function ProductQuantities({data}){
 const {t}=useAccount()
 return <><h2>{t('Products collected','सङ्कलित उत्पादन')}</h2>{data.products.map(x=><p className="row" key={x.name+x.unit}>{x.name}<strong>{x.quantity} {['kg','100g'].includes(x.unit)?'g':t(...labels[x.unit])}</strong></p>)}</>
}
