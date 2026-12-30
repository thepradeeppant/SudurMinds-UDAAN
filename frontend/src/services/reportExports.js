export function download(csv){
 const href=URL.createObjectURL(new Blob([csv],{type:'text/csv;charset=utf-8'}))
 const a=document.createElement('a')
 a.href=href
 a.download='sajha-yatra-report.csv'
 a.click()
 setTimeout(()=>URL.revokeObjectURL(href),1000)
}
