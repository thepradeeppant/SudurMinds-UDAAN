export const holdPath=(id,action)=>'/reservations/'+id+'/'+action
export const sum=items=>items.reduce((total,item)=>total+item.subtotal,0)
export const assigned=(items,pos)=>items.filter(x=>x.position===pos).reduce((total,x)=>total+x.quantity,0)
