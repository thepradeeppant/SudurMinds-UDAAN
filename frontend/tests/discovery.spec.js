import {expect,test} from '@playwright/test'
import {AxeBuilder} from '@axe-core/playwright'
import {spawn} from 'node:child_process'
import {once} from 'node:events'
import {fileURLToPath} from 'node:url'
import path from 'node:path'

const root=fileURLToPath(new URL('../../',import.meta.url))
const python=path.join(root,'.venv',process.platform==='win32'?'Scripts/python.exe':'bin/python')
const fixture=`
import sys,logging
sys.path.insert(0,"backend/tests")
from threading import Thread
from werkzeug.serving import make_server
from backend.app import create_app
from test_discovery import setup_routes
logging.getLogger('werkzeug').setLevel(logging.ERROR)
app=create_app()
assert app.testing
with app.app_context():
    setup_routes(app)
with make_server("127.0.0.1",5011,app) as server:
    Thread(target=server.serve_forever,daemon=True).start()
    print("ready",flush=True)
    try:input()
    finally:
        server.shutdown()
        app.extensions["test_directory"].cleanup()
`
async function check(page){
  const {violations}=await new AxeBuilder({page}).withTags(['wcag2a','wcag2aa','wcag21aa','wcag22aa']).analyze()
  expect(violations.map(v=>[v.id,v.nodes.map(n=>n.target)])).toEqual([])
  expect(await page.locator('html').evaluate(el=>el.scrollWidth<=el.clientWidth)).toBe(true)
}

test('controlled route, stale search, keyboard map, session, reorder and outage',async({page},info)=>{
  test.setTimeout(95000)
  const env={...process.env,APP_ENV:'testing'}
  delete env.SQLITE_DATABASE_PATH
  delete env.SECRET_KEY
  const server=spawn(python,['-c',fixture],{cwd:root,env,stdio:['pipe','pipe','inherit']})
  const exit=once(server,'exit')
  const button=name=>page.getByRole('button',{name,exact:typeof name==='string'})
  const search=()=>button(/Find stops/).click()
  const summary=page.locator('.stats')
  const calls=[]
  try{
    await Promise.race([once(server.stdout,'data'),exit.then(()=>{throw new Error('Fixture failed')})])
    await page.addInitScript(()=>{
      globalThis.locationReads=0
      Object.defineProperty(navigator,'geolocation',{value:{getCurrentPosition(success){
        globalThis.locationReads++
        success({coords:{latitude:28.70012345,longitude:80.60012345}})
      }}})
    })
    page.on('request',r=>calls.push(r.url()+(r.postData()||'')))
    await page.setViewportSize({width:1360,height:940})
    await page.goto('/plan')
    await button('Use my location').click()
    await expect(button('Allow location')).toBeVisible()
    expect(await page.evaluate(()=>globalThis.locationReads)).toEqual(0)
    await button('Allow location').click()
    expect(await page.evaluate(()=>globalThis.locationReads)).toEqual(1)
    await page.locator('.travel-options summary').click()
    await button('20').click()
    await search()
    await expect(page.locator('.stop-card')).toHaveCount(1)
    await expect(page.getByText('+20 min',{exact:true})).toBeVisible()
    const marker=button('Show stop Reed Valley')
    await marker.focus()
    await page.keyboard.press('Enter')
    await expect(button('Reed Valley')).toBeFocused()
    await expect(marker).toHaveAttribute('aria-pressed','true')
    await button('Add stop').click()
    await expect(summary).toContainText('110 min')
    await expect(summary).toContainText('90 min')
    await expect(page.locator('.chosen')).toHaveCount(1)
    await page.reload()
    await page.locator('.travel-options summary').click()
    await expect(summary).toContainText('110 min')
    await check(page)
    await button('Remove stop').click()
    await expect(summary).toContainText('0 / 3')
    let release,arrived
    const hold=new Promise(resolve=>{release=resolve})
    const sent=new Promise(resolve=>{arrived=resolve})
    await page.route('**/api/discovery/search',async route=>{
      const response=await route.fetch()
      arrived()
      await hold
      await route.fulfill({response}).catch(()=>{})
    },{times:1})
    await search()
    await sent
    await page.getByLabel('Custom detour in minutes').fill('19')
    await search()
    await expect(page.getByText('No matching stops')).toBeVisible()
    release()
    await page.waitForTimeout(200)
    await expect(page.locator('.stop-card')).toHaveCount(0)
    await button('60').click()
    await search()
    await expect(page.locator('.stop-card')).toHaveCount(3)
    await button('Add stop').first().click()
    await expect(summary).toContainText('1 / 3')
    await button('Add stop').first().click()
    await expect(summary).toContainText('115 min')
    await page.screenshot({path:info.outputPath('route.png'),fullPage:true})
    await button(/Move down 1|Move down Reed/).click()
    await expect(summary).toContainText('170 min')
    await expect(page.getByText(/Over the limit/)).toBeVisible()
    await button('Suggest order').click()
    await expect(summary).toContainText('115 min')
    await page.setViewportSize({width:320,height:720})
    await button('Map').click()
    await expect(marker).toBeVisible()
    await marker.press('Space')
    await expect(button('1. Reed Valley')).toBeFocused()
    await button('1. Reed Valley').click()
    await expect(marker).toHaveAttribute('aria-pressed','true')
    await button('नेपाली').click()
    await expect(page.getByText('यात्रा मार्ग बनाउनुहोस्')).toBeVisible()
    await check(page)
    await button('EN (English)').click()
    await page.route('**/api/discovery/search',r=>r.fulfill({json:{mode:'browse',reason:'quota'}}),{times:1})
    await search()
    await expect(page.getByText('Browse only')).toBeVisible()
    await expect(page.locator('.stop-card,.stats,.route-map')).toHaveCount(0)
    await button('Retry').click()
    await expect(summary).toContainText('115 min')
    expect(calls.some(r=>/70012345|60012345|openstreetmap|openrouteservice/i.test(r))).toBe(false)
    expect(await page.evaluate(()=>JSON.stringify(sessionStorage))).not.toMatch(/70012345|60012345/)
  } finally {
    if(server.exitCode===null)server.stdin.end('\n')
    await exit
  }
})
