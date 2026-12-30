import {test,expect} from 'vitest'
import {closed,actionable,states} from './services/bookings'
import {noticePath} from './services/notifications'
test('requests end before confirmation and notices use separate routes',()=>{
  expect(states.confirmed).toBeUndefined()
  expect(closed({status:'awaiting_allocation'})).toBe(false)
  expect(actionable({status:'expired'})).toBe(true)
  expect(noticePath({audience:'coordinator',target:'part'})).toBe('/coordinator/requests/part')
})
