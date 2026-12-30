import {test,expect} from 'vitest'
import {render,screen,cleanup} from '@testing-library/react'
import {AccountContext} from './services/auth'
import ImpactPreview from './components/ImpactPreview'
import Corridor from './components/Corridor'
import routes from './services/corridor.json'
import {dayVisits,dayLine,tripDate} from './services/tripDays'

test('daily map follows edits and checkout without billing a stay twice',()=>{
  const data={
    preferences:{days:2},
    map:{anchors:[{},...['a','b'].map(stop=>({stop,profile:{language:'en',title:stop}})),{}],
      boundaries:[0,1,3,4],geometry:[0,1,2,3,4]},
    plan:{issues:[],items:[
      {stop:'a',day:1,start:540,end:600,category:'meal'},
      {stop:'b',day:1,start:1110,end:1890,category:'stay'},
      {stop:'b',day:2,start:480,end:525,category:'meal'}
    ]}
  }
  expect(dayVisits(data,1,'en').map(v=>v.id)).toEqual(['a','b'])
  expect(dayLine(data,1)).toEqual([0,1,2,3])
  expect(dayLine(data,2)).toEqual([3,4])
  const checkout=dayVisits(data,2,'en')[0]
  expect(checkout.checkout).toBe('07:30')
  expect(checkout.items.map(x=>x.category)).toEqual(['meal'])
  data.plan.items.shift()
  expect(dayVisits(data,1,'en').map(v=>v.id)).toEqual(['b'])
  expect(tripDate('2026-12-31T07:00',2)).toBe('2027-01-01')
})
test('impact is projected and never promises income',()=>{
  render(<AccountContext.Provider value={{t:en=>en}}><ImpactPreview summary={{local:325000,external:100000,unknown:0,local_percent:76.47,communities:1,providers:1,unassigned:0}}/></AccountContext.Provider>)
  expect(screen.getByText(/76.47%/)).toBeTruthy()
  expect(screen.getByText(/no provider income/)).toBeTruthy()
  cleanup()
})
test('public landmark road check preserves provider values and limitations',()=>{
  expect(routes.via.seconds-routes.direct.seconds).toBeCloseTo(186.6)
  expect(routes.via.offsets.at(-1)).toBe(147)
  render(<AccountContext.Provider value={{t:en=>en}}><Corridor/></AccountContext.Provider>)
  expect(screen.getByText(/3 min 7 sec/)).toBeTruthy()
  expect(screen.getByText(/unverified/)).toBeTruthy()
  cleanup()
})
