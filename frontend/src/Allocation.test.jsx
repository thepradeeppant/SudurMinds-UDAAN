import {test,expect} from 'vitest'
import {path,reasons,states} from './services/allocations'
import {events} from './services/bookings'
test('coordinator allocation stays separate from traveller and confirmed states',()=>{
  expect(path('part')).toBe('/coordinator/requests/part/allocation')
  expect(states.confirmed).toBeUndefined()
  for(const key of ['held','partially_held']){
    expect(events[key]).toHaveLength(2)
    expect(states[key]).toHaveLength(2)
  }
  for(const reason of Object.values(reasons))expect(reason.every(Boolean)).toBe(true)
})
