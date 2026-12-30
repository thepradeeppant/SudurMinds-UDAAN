import {api} from './auth'
export const readNotices=id=>api('/notifications/'+(id?id+'/read':'read-all'),'POST')
export const noticePath=x=>x.workflow?({provider:'/provider/tasks/',coordinator:'/workflows/',traveller:'/trips/'})[x.audience]+x.target:(x.audience==='coordinator'?'/coordinator':'')+'/requests/'+x.target
