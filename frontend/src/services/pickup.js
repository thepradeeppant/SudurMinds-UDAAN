export const pickupPath=(id,local)=>'/pickup/'+id+(local?'/verify':'/issue')
export const readyItems=(items,stamp)=>items.filter(i=>i.category==='product'&&i.state==='ready'&&i.start_at<=stamp&&stamp<i.end_at)
