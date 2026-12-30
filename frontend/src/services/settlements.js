export const available=x=>Math.max(0,x.unsettled-x.held)
export const maySettle=x=>!x.blocked&&x.kind==='group'&&(x.direct||x.assist)&&available(x)>0
