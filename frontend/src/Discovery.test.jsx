import {afterEach,expect,test,vi} from 'vitest'
import {act,cleanup,fireEvent,render,screen} from '@testing-library/react'
import L from 'leaflet'
import RouteMap from './components/RouteMap'
import {AccountContext} from './services/auth'
import {defaults,duration,remember,restore,nearest} from './services/journey'
import LocationConsent from './components/LocationConsent'

const places=[{public_id:'a',latitude:20,longitude:70},{public_id:'b',latitude:21,longitude:76}]
const t=en=>en
afterEach(()=>{cleanup();sessionStorage.clear();vi.unstubAllGlobals();vi.unstubAllEnvs();vi.restoreAllMocks()})

test('preserves only public IDs and journey settings for a fresh lookup',()=>{
  const form=defaults(places,'demo')
  remember({...form,coords:{latitude:42},geometry:[],key:'private'},'demo')
  expect(restore(places,'demo')).toEqual(form)
  expect(restore(places,'live')).toBeNull()
  expect(JSON.stringify(sessionStorage)).not.toMatch(/coords|latitude|geometry|private/)
  expect(restore(places.slice(1),'demo')).toBeNull()
  remember({...form,selected:['invalid']},'demo')
  expect(restore(places,'demo')).toBeNull()
  remember({...form,departure:'2001-01-01T00:00'},'demo')
  expect(restore(places,'demo')).toBeNull()
})
test('nearest is a local public place and exact seconds stay visible',()=>{
  expect(nearest(places,{latitude:20.9,longitude:75})).toBe(places[1])
  expect(duration(0,t)).toBe('0 min')
  expect(duration(20,t)).toBe('20 sec')
  expect(duration(1201,t)).toBe('20 min 1 sec')
})
test('manual mode avoids requesting location again',()=>{
  const ask=vi.fn()
  vi.stubGlobal('navigator',{geolocation:{getCurrentPosition:ask}})
  const view=<AccountContext.Provider value={{t}}><LocationConsent places={places}/></AccountContext.Provider>
  render(view)
  fireEvent.click(screen.getByText('Use my location'))
  fireEvent.click(screen.getByText('Choose manually'))
  cleanup()
  render(view)
  expect(screen.queryByText('Allow location')).toBeNull()
  expect(ask).not.toHaveBeenCalled()
})
test('a denied device request offers manual entry',()=>{
  vi.stubGlobal('isSecureContext',true)
  vi.stubGlobal('navigator',{geolocation:{getCurrentPosition:(_,reject)=>reject()}})
  render(<AccountContext.Provider value={{t}}><LocationConsent places={places}/></AccountContext.Provider>)
  fireEvent.click(screen.getByText('Use my location'))
  fireEvent.click(screen.getByText('Allow location'))
  expect(screen.getByRole('alert').textContent).toContain('Choose a place manually')
})

test('optional tiles need explicit consent and errors restore the local diagram',()=>{
  vi.stubEnv('VITE_MAP_MODE','osm')
  vi.stubGlobal('ResizeObserver',class {observe(){} disconnect(){}})
  let fail
  const tiles=vi.spyOn(L,'tileLayer').mockImplementation(()=>({
    once(event,callback){if(event==='tileerror')fail=callback;return this},
    addTo(){}
  }))
  const points=[[28.7,80.6],[28.87,80.18]]
  const data={mode:'live',matches:[],selected:[],direct:points,geometry:points}
  render(<AccountContext.Provider value={{t,language:'en'}}>
    <RouteMap data={data} points={points} names={['Origin','Destination']}/>
  </AccountContext.Provider>)
  expect(tiles).not.toHaveBeenCalled()
  fireEvent.click(screen.getByText('Load OpenStreetMap'))
  expect(tiles).toHaveBeenCalledOnce()
  expect(screen.getByRole('link').textContent).toContain('OpenStreetMap contributors')
  act(()=>fail())
  expect(screen.getByRole('status').textContent).toContain('Tiles unavailable')
  expect(screen.getByText('Illustrative map')).toBeTruthy()
})
