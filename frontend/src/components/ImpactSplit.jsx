import './impact.css'

// The legend is also the accessible, exact alternative to the decorative ring.
// Negative corrections have no honest pie slice, so show only the amounts.
export default function ImpactSplit({rows,center,caption,format}){
  const total=rows.reduce((sum,row)=>sum+row.value,0)
  const chart=total>0&&rows.every(row=>row.value>=0)
  const colors=['#17634f','#c66031','#48729b','#967135']
  const gradient=chart&&rows.map(({value},i)=>{
    const before=rows.slice(0,i).reduce((sum,row)=>sum+row.value,0)
    return colors[i]+' '+before/total*100+'% '+(before+value)/total*100+'%'
  })
  return <div className="impact-split">
    {chart&&<div className="split-ring" style={{background:'conic-gradient('+gradient.join(',')+')'}}>
      <div><b>{center}</b><span>{caption}</span></div>
    </div>}
    <ul>{rows.map(({label,value},i)=><li key={label}>
      {chart&&<i aria-hidden="true" style={{background:colors[i]}}/>}
      <span>{label}</span><b>{format(value)}</b>
    </li>)}</ul>
  </div>
}
