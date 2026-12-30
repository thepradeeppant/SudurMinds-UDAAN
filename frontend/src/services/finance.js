export const labels={
 payment:['Payment','भुक्तानी'],settlement:['Settlement','फर्छ्योट'],refund:['Refund','फिर्ता'],reverse:['Reversal','उल्टाइएको'],
 quoted:['Quoted','प्रस्तावित'],confirmed:['Confirmed','पुष्टि'],completed:['Completed','सम्पन्न'],gross:['Verified payments','प्रमाणित भुक्तानी'],net:['Recorded local revenue','स्थानीय आम्दानी'],received:['Provider receipts','प्रदायकले पाएको'],outstanding:['Outstanding','तिर्न बाँकी'],unsettled:['Unsettled','फर्छ्योट बाँकी'],refunded:['Refunded','फिर्ता भएको'],reversed:['Reversed','उल्टाइएको'],pending:['Awaiting verification','प्रमाणीकरण बाँकी'],under_review:['Under review','समीक्षामा'],
 participating:['Participating providers','सहभागी प्रदायक'],earning:['Earning providers','आर्जन गर्ने प्रदायक'],households:['Verified households','प्रमाणित घरपरिवार'],unknown:['Household unknown','घरपरिवार अज्ञात'],nonstay:['Non-stay only','बास बाहेक'],mixed:['Mixed roles','मिश्रित काम'],
 visits:['Community visits','समुदाय भ्रमण'],organizers:['Organizers','आयोजक'],repeat:['Repeat organizers','दोहोरिएका आयोजक'],groups:['Group visits','समूह भ्रमण'],individual:['Itinerary visits','यात्रा भ्रमण'],guests:['Reported party sizes','समूहको जम्मा संख्या'],
 cash:['Cash','नगद'],wallet:['External wallet / QR','बाह्य वालेट / क्यूआर'],bank:['External bank transfer','बाह्य बैंक भुक्तानी'],simulated:['Simulated online payment','नमुना अनलाइन भुक्तानी']
}
export const total=(items,key)=>items.reduce((s,x)=>s+(x[key]??0),0)
export const groupByPart=items=>Object.values(Object.groupBy(items,x=>x.part))
export const fields=form=>Object.fromEntries(new FormData(form))
export function paisa(value){
  const [n,d='']=String(value).split('.')
  return Number(n)*100+Number(d.padEnd(2,'0'))
}
