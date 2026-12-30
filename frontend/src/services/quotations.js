export const scaled=unit=>unit==='kg'?1000:unit==='100g'?100:1
export const lineTotal=x=>Math.round(x.price*x.quantity/scaled(x.unit))
export const quoteTotal=(lines,fees)=>lines.reduce((n,x)=>n+lineTotal(x),0)+fees.reduce((n,x)=>n+x.amount,0)
export const currentQuote=p=>p.quotes.find(q=>q.revision===p.revision&&q.result==='open')
