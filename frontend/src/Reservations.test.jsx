import {test,expect} from 'vitest'
import {assigned,sum,holdPath} from './services/reservations'
test('add the replacement to existing shares once',()=>{
  const lines=[{position:1,quantity:8,subtotal:400000},{position:1,quantity:7,subtotal:350000},{position:2,quantity:1,subtotal:200000}]
  expect(assigned(lines,1)).toBe(15)
  lines.push({position:1,quantity:5,subtotal:250000})
  expect(assigned(lines,1)).toBe(20)
  expect(sum(lines)).toBe(1200000)
  expect(holdPath('r','extend')).toBe('/reservations/r/extend')
})
