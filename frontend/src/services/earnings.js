export const links=[
 ['earnings','Overview','सारांश'],['payments','Transactions','कारोबार'],['settlements','Settlements','फर्छ्योट'],['impact','Impact','प्रभाव'],['corrections','Corrections','सुधार'],['imports','Import review','आयात समीक्षा']
]
export function month(previous=false){
 const today=new Date(Date.now()+20700000)
 const start=new Date(Date.UTC(today.getUTCFullYear(),today.getUTCMonth()-Number(previous),1))
 const end=previous?new Date(Date.UTC(today.getUTCFullYear(),today.getUTCMonth(),0)):today
 return {from:start.toISOString().slice(0,10),to:end.toISOString().slice(0,10)}
}
