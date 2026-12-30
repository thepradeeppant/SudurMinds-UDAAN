export const taskPath=id=>'/provider/tasks/'+id
export const responsePath=(id,assisted)=>assisted?'/coordinator/tasks/'+id+'/assisted-response':taskPath(id)+'/respond'
export const reasons={capacity:['Insufficient capacity','क्षमता अपुग'],unavailable:['Unavailable','उपलब्ध छैन'],requirements:['Requirements do not match','आवश्यकता मिलेन'],other:['Other','अन्य']}
export const inNepal=seconds=>new Date((seconds+20700)*1000).toISOString().slice(0,16)
export const nepaliTime=value=>Date.parse(value+'+05:45')/1000
