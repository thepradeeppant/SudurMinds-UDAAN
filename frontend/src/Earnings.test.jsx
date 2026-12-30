import {test,expect} from 'vitest'
import {paisa,total,groupByPart} from './services/finance'
import {entry} from './services/payments'
import {maySettle} from './services/settlements'
import {noticePath} from './services/notifications'
import {byAmount} from './services/impactReports'
test('preserves paisa',()=>{expect(paisa('0.07')).toBe(7);expect(paisa('192.5')).toBe(19250)})
test('one payment across a community',()=>{expect(groupByPart([{part:'a'},{part:'a'},{part:'b'}])).toHaveLength(2)})
test('payment targets the eligible assignment',()=>{expect(entry({id:'x',part:'p',version:'v',kind:'saved'},{amount:'3.25'})).toEqual({part:'p',version:'v',amount:325,earning:'x'})})
test('pending settlement cannot be allocated twice',()=>expect(maySettle({kind:'group',assist:true,unsettled:100,held:100})).toBe(false))
test('finance notification links',()=>expect(noticePath({audience:'traveller',event:'finance',target:'x'})).toBe('/trips/x/payments'))
test('report reconciles',()=>{const data=byAmount({meal:700000,product:1000000,guide:200000});expect(data[0][0]).toBe('product');expect(total(data.map(([,net])=>({net})),'net')).toBe(1900000)})
