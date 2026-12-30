import ParticipationSummary from '../components/ParticipationSummary'
import VisitorTrends from '../components/VisitorTrends'
import ProductQuantities from '../components/ProductQuantities'
export default function CommunityImpact({data}){
 return <><ParticipationSummary data={data}/><VisitorTrends data={data}/><ProductQuantities data={data}/></>
}
