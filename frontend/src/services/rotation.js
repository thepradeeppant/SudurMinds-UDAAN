export const communityPath=id=>'/communities/'+id
export const specPath=id=>communityPath(id)+'/specifications'
export const canConfigure=(user,id)=>user.memberships.some(m=>m.status==='active'&&m.role==='coordinator'&&m.community===id)
export const hours=(t,n)=>n+' '+t('hours','घण्टा')
