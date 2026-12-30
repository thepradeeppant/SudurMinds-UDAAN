import {test,expect} from '@playwright/test'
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
from backend.app.db import get_db,execute
from backend.app.validation import hash_password
from test_itinerary_demo import fixture_data
from test_bookings import demo
logging.getLogger('werkzeug').setLevel(logging.ERROR)
app=create_app()
assert app.testing
with app.app_context():
    fixture_data(app)
    demo(app)
    with get_db():
        execute("UPDATE users SET password_hash=? WHERE email IN ('coordinator-a@example.invalid','traveller-a@example.invalid')",hash_password(input()))
with make_server("127.0.0.1",5011,app) as server:
    Thread(target=server.serve_forever,daemon=True).start()
    print("ready",flush=True)
    try:
        input()
    finally:
        server.shutdown()
        app.extensions["test_directory"].cleanup()
`
async function check(page){
  const {violations}=await new AxeBuilder({page}).withTags(['wcag2a','wcag2aa','wcag21aa','wcag22aa']).analyze()
  expect(violations.map(v=>[v.id,v.nodes.map(n=>n.target)])).toEqual([])
  expect(await page.locator('html').evaluate(el=>el.scrollWidth<=el.clientWidth)).toBe(true)
}
const pwd=crypto.randomUUID()
async function login(page,role){
  await page.goto('/login')
  await page.locator('[name=identifier]').fill(role+'-a@example.invalid')
  await page.locator('[name=password]').fill(pwd)
  await button(page,'Sign in').click()
  await expect(page).toHaveURL(/account$/)
}
const button=(p,name)=>p.getByRole('button',{name,exact:typeof name==='string'})
let server,exit
test.beforeEach(async()=>{
  const env={...process.env,APP_ENV:'testing'}
  delete env.SQLITE_DATABASE_PATH
  delete env.SECRET_KEY
  server=spawn(python,['-c',fixture],{cwd:root,env,stdio:['pipe','pipe','inherit']})
  exit=once(server,'exit')
  server.stdin.write(pwd+'\n')
  await Promise.race([once(server.stdout,'data'),exit.then(()=>{throw new Error('Fixture failed')})])
})
test.afterEach(async()=>{
  if(server.exitCode===null)server.stdin.end('\n')
  await exit
})

test('saved trip excludes external expense, survives refresh, owner cancels',async({page,browser})=>{
  test.setTimeout(120000)
  await login(page,'traveller')
  await page.goto('/itinerary')
  await button(page,/Open sample itinerary/).click()
  await button(page,'Save itinerary').click()
  await page.getByRole('link',{name:/Review saved trip/}).click()
  await button(page,'Review request').click()
  await expect(page.locator('.rq-total strong')).toHaveText('NPR 3,250')
  await expect(page.getByText(/Excluded · Wildlife/)).toBeVisible()
  await check(page)
  await page.getByLabel(/I reviewed/).check()
  await button(page,'Submit request').click()
  await expect(page.locator('.rq-state')).toHaveText('Submitted')
  const ref=await page.locator('.rq h1').innerText()
  await page.reload()
  await expect(page.locator('.rq h1')).toHaveText(ref)
  const context=await browser.newContext()
  const coordinator=await context.newPage()
  await login(coordinator,'coordinator')
  await coordinator.goto('/coordinator/requests')
  await coordinator.reload()
  await coordinator.getByRole('link',{name:new RegExp(ref)}).click()
  await expect(coordinator.locator('.rq h1')).toHaveText(ref)
  await expect(coordinator.locator('.rq-total strong')).toHaveText('NPR 3,250')
  await expect(coordinator.locator('.rq')).not.toContainText('Wildlife')
  await expect(coordinator.locator('.rq')).not.toContainText('Private budget')
  page.once('dialog',d=>d.accept())
  await button(page,'Cancel entire request').click()
  await expect(page.locator('.rq-state')).toHaveText('Cancelled')
  await page.getByText('Request history').click()
  await expect(page.locator('details ol li')).toHaveCount(2)
  await coordinator.reload()
  await expect(coordinator.locator('.rq-state')).toHaveText('Cancelled')
  await context.close()
})
