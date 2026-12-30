import {test,expect} from 'vitest'
import {render,screen,cleanup} from '@testing-library/react'
import {AccountContext} from './services/auth'
import ImpactPreview from './components/ImpactPreview'
import Corridor from './components/Corridor'
import routes from './services/corridor.json'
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
