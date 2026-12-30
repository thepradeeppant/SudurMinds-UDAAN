import {test,expect} from 'vitest'
import {preferences,minute,entries,money} from './services/planner'
import {render,screen,cleanup} from '@testing-library/react'
import {AccountContext} from './services/auth'
import PlanConflicts from './components/PlanConflicts'

test('route handoff keeps references and excludes geometry',()=>{
  const p=preferences({selected:['stop'],geometry:[42,21],coords:{longitude:45},scope:'trip'})
  expect(p.selected).toEqual(['stop'])
  expect(p).not.toHaveProperty('geometry')
  expect(p).not.toHaveProperty('coords')
  expect(minute('07:30')).toBe(450)
  expect(money(425000)).toBe('NPR 4,250')
})
test('the client submits choices without financial authority',()=>{
  const x={id:'service',quantity:1,day:1,start:600,locked:true}
  expect(entries({items:[{...x,price:0,beneficiary:'local',cost:0}]})).toEqual([x])
})
test('conflicts offer a change without relaxing constraints',()=>{
  render(<AccountContext.Provider value={{t:en=>en}}><PlanConflicts issues={['budget','locked']}/></AccountContext.Provider>)
  expect(screen.getByRole('alert').textContent).toContain('increase the budget')
  cleanup()
})
