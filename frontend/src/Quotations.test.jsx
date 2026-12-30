import {test,expect} from 'vitest'
import {quoteTotal,currentQuote,lineTotal} from './services/quotations'
test('one flat fee, 20 meals and bags',()=>{
  expect(quoteTotal([{quantity:20,price:35000},{quantity:20,price:50000},{quantity:1,price:200000}],[])).toBe(1900000)
  expect(lineTotal({quantity:500,unit:'kg',price:101})).toBe(51)
})
test('only current open terms can be accepted',()=>{
  expect(currentQuote({revision:2,quotes:[{revision:1,result:'open'},{revision:2,result:'expired'}]})).toBeUndefined()
})
