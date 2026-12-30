export const servicePath=(id,action)=>'/fulfilment/'+id+'/'+action
export const canVerify=(item,stamp)=>item.state==='delivered'&&stamp>=item.delivered_at+48*3600
