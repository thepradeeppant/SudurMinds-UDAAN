import * as matchers from '@testing-library/jest-dom/matchers'
import {cleanup,render,screen} from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import {afterEach,expect,it,vi} from 'vitest'
import {MemoryRouter} from 'react-router'
import ListingForm from './components/ListingForm'
import SearchFilters from './components/SearchFilters'
import {Results} from './pages/Explore'
import {AccountContext} from './services/auth'
import {local,money} from './services/marketplace'

expect.extend(matchers)
const t=en=>en
const show=child=>render(<MemoryRouter><AccountContext.Provider value={{t,language:'en'}}>{child}</AccountContext.Provider></MemoryRouter>)
afterEach(cleanup)
it('shows lodging fields only for stays',async()=>{
  const user=userEvent.setup()
  show(<ListingForm path="/example"/>)
  const category=screen.getByLabelText('Category')
  expect(screen.queryByLabelText('Rooms')).toBeNull()
  await user.selectOptions(category,'stay')
  expect(screen.getByLabelText('Beds')).toBeRequired()
  await user.selectOptions(category,'product')
  expect(screen.queryByLabelText('Rooms')).toBeNull()
  expect(screen.getByLabelText('Community pickup point')).toBeRequired()
})
it('submits search criteria',async()=>{
  const apply=vi.fn()
  const user=userEvent.setup()
  show(<SearchFilters params={new URLSearchParams()} apply={apply} communities={[]}/>)
  await user.selectOptions(screen.getByLabelText('Category'),'meal')
  await user.click(screen.getByRole('button',{name:'Search'}))
  expect(apply).toHaveBeenCalledWith({category:'meal'})
})
it('announces empty and loading states',()=>{
  show(<Results data={{total:0}}/>)
  expect(screen.getByRole('status')).toHaveTextContent('No matching')
  cleanup()
  show(<Results/>)
  expect(screen.getByRole('status')).toHaveTextContent('Loading')
})
it('shows the approved price basis and language fallback',()=>{
  expect(money({price:12345,unit:'piece'},t)).toBe('NPR 123.45 / piece')
  expect(money({free:true},t)).toBe('Free')
  expect(local({language:'ne',title:'नमुना'},'en').lang).toBe('ne')
})
