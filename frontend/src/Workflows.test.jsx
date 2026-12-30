import {test,expect} from 'vitest'
import {labels,tripPath,urgent,waiting,active,ended} from './services/workflows'
import {noticePath} from './services/notifications'
import {responsePath,nepaliTime,inNepal} from './services/providerTasks'
import {readyItems} from './services/pickup'
import {canVerify} from './services/fulfilment'
test('each operational state has two language labels',()=>{
  for(const k of [...active,...waiting,...ended,'disputed','suspended','completed'])expect(labels[k].every(Boolean)).toBe(true)
})
test('assignments and personal visits open in separate views',()=>{
  expect(noticePath({target:'x',workflow:true,audience:'provider'})).toBe('/provider/tasks/x')
  expect(noticePath({target:'x',workflow:true,audience:'coordinator'})).toBe(tripPath('x',true))
  expect(noticePath({target:'x',workflow:true,audience:'traveller'})).toBe(tripPath('x'))
  expect(responsePath('a',true)).toBe('/coordinator/tasks/a/assisted-response')
  expect(responsePath('a',false)).toBe('/provider/tasks/a/respond')
})
test('priorities reflect who must act',()=>{
  expect(urgent({state:'consent'},'traveller')).toBe(true)
  expect(urgent({state:'reallocate'},'coordinator')).toBe(true)
  expect(urgent({task:{state:'offered'}},'provider')).toBe(true)
})
test('offline times use Nepal local time',()=>{
  expect(inNepal(0)).toBe('1970-01-01T05:45')
  expect(nepaliTime(inNepal(3600))).toBe(3600)
})
test('collection window ends before another one begins',()=>{
  const i={category:'product',state:'ready',start_at:100,end_at:200}
  expect(readyItems([i],100)).toEqual([i])
  expect(readyItems([i],200)).toEqual([])
  expect(readyItems([{...i,state:'completed'}],120)).toEqual([])
})
test('receipt fallback waits 48 hours',()=>{
  expect(canVerify({state:'delivered',delivered_at:1},172800)).toBe(false)
  expect(canVerify({state:'delivered',delivered_at:1},172801)).toBe(true)
})
