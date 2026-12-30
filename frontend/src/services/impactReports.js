export const byAmount=data=>Object.entries(data).sort((a,b)=>b[1]-a[1])
export const query=filters=>new URLSearchParams(filters).toString()
