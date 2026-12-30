import {test,expect} from 'vitest'
import {render,screen,cleanup} from '@testing-library/react'
import {AccountContext} from './services/auth'
import {Total} from './components/RequestSummary'
test('unknown group price never appears as zero',()=>{
  render(<AccountContext.Provider value={{t:x=>x}}><Total amount={null} guests={20}/></AccountContext.Provider>)
  expect(screen.getByText('Needs a quote')).toBeTruthy()
  expect(screen.queryByText(/NPR/)).toBeNull()
  cleanup()
})
