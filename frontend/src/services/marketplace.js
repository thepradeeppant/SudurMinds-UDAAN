export const categories = {
  meal:['Meals','खाना'],stay:['Stays','बास'],guide:['Guides','पथप्रदर्शक'],
  culture:['Cultural activities','सांस्कृतिक गतिविधि'],farm:['Farms','कृषि भ्रमण'],
  workshop:['Workshops','कार्यशाला'],product:['Local products','स्थानीय उत्पादन']
}
const activities=['person','group','session']
export const units={
  meal:['person','meal','group'],stay:['room_night','person_night'],guide:['hour','half_day','day','group'],
  culture:activities,farm:activities,workshop:activities,product:['piece','pack','set','100g','kg']
}
export const labels={
  person:['person','व्यक्ति'],meal:['meal','छाक'],group:['group','समूह'],session:['session','सत्र'],
  room_night:['room per night','कोठा प्रति रात'],person_night:['person per night','व्यक्ति प्रति रात'],
  hour:['hour','घण्टा'],half_day:['half day','आधा दिन'],day:['day','दिन'],piece:['piece','गोटा'],
  pack:['pack','प्याक'],set:['set','सेट'],'100g':['100 g','१०० ग्राम'],kg:['kg','किलो']
}
export const access={
  step_free:['Step-free entry','सिँढी बिनाको प्रवेश'],wheelchair:['Wheelchair access','ह्विलचेयर पहुँच'],
  toilets:['Accessible toilets','पहुँचयुक्त शौचालय'],seating:['Seating','बस्ने ठाउँ'],
  children:['Child-friendly','बालमैत्री'],photography:['Photography permitted','फोटो खिच्न अनुमति']
}
export const details={
  location:['Approximate location','अनुमानित स्थान'],languages:['Languages spoken','बोलिने भाषा'],
  terrain:['Terrain','भूभाग'],distance:['Walking distance','हिँड्ने दूरी'],rules:['Visitor rules','आगन्तुक नियम'],
  story:['Cultural story','सांस्कृतिक कथा'],diet:['Dietary options','खानाका विकल्प'],allergens:['Allergens','एलर्जी गराउने तत्व'],
  difficulty:['Difficulty','कठिनाइ'],etiquette:['Local etiquette','स्थानीय शिष्टाचार'],clothing:['Clothing','पहिरन'],
  includes:['Included','समावेश'],excludes:['Excluded','समावेश नभएको']
}
export const states={
  draft:['Draft','मस्यौदा'],pending:['Pending review','समीक्षामा'],published:['Published','प्रकाशित'],
  changes:['Changes requested','सुधार आवश्यक'],unpublished:['Unpublished','अप्रकाशित'],suspended:['Suspended','निलम्बित'],
  withdrawn:['Withdrawn','फिर्ता'],expired:['Expired','म्याद सकिएको']
}
export const scopeLabels={
  community:['Community representative','समुदाय प्रतिनिधि'],provider:['Provider approval including price','मूल्यसहित प्रदायकको स्वीकृति'],
  culture:['Cultural representative and contributors','सांस्कृतिक प्रतिनिधि र योगदानकर्ता'],
  rights:['Photo rights holder','फोटो अधिकारधनी'],participants:['People pictured','तस्बिरमा देखिएका व्यक्ति'],
  pickup:['Coordinator pickup approval','सङ्कलनको संयोजक स्वीकृति']
}
export const answer={unknown:['Unknown','थाहा छैन'],yes:['Yes','हो'],no:['No','होइन']}
export function local(r,language){
  const alternate=language!==r.language&&r.alt_title
  return alternate?{title:r.alt_title,description:r.alt_description,lang:language}:{...r,lang:r.language}
}
export function money(item,t){
  return item.free?t('Free','निःशुल्क'):'NPR '+(item.price/100).toLocaleString('en-US',{maximumFractionDigits:2})+' / '+t(...labels[item.unit])
}
export function dateTime(time,language){
  return new Intl.DateTimeFormat(language==='ne'?'ne-NP':'en-GB',{dateStyle:'medium',timeStyle:'short',timeZone:'Asia/Kathmandu'}).format(new Date(time))
}
export const paisa=n=>Math.round(Number(n)*100)
export const clock=n=>[Math.floor(n/60)%24,n%60].map(x=>String(x).padStart(2,'0')).join(':')
export function weekdays(language){
  const format=new Intl.DateTimeFormat(language==='ne'?'ne-NP':'en',{weekday:'long',timeZone:'UTC'})
  return Array.from({length:7},(_,i)=>format.format(Date.UTC(2025,0,6+i)))
}
export function readContent(data){
  return Object.fromEntries(Object.entries(data).filter(([k,v])=>k.startsWith('c_')&&v.trim()).map(([k,v])=>[k.slice(2),v.trim()]))
}
export function options(items,t){
  return Object.entries(items).map(([value,pair])=>({value,label:t(...pair)}))
}
