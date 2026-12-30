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
from test_bookings import Order
from test_allocation import catalogue
from backend.app.db import uid
logging.getLogger('werkzeug').setLevel(logging.ERROR)
app=create_app()
assert app.testing
with app.app_context():
    o=Order(fixture_data(app))
    catalogue(app)
    q=o.issue()
    o.c.api('quotes/'+q+'/accept',version=3,ack=True,key=uid())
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


async function open(page){
  await page.goto('/coordinator/requests')
  await page.getByRole('searchbox').fill('NO-SUCH-ORDER')
  await expect(page.locator('article')).toHaveCount(0)
  await button(page,'Clear filters').click()
  await page.locator('article a').first().click()
  await page.getByRole('link',{name:/Collective allocation/}).click()
  await expect(page.locator('.allocation h1')).toBeVisible()
}
async function proposal(page){
  await open(page)
  for(let i=0;i<3;i++){
    const form=page.locator('.allocation details[open] form').first()
    await form.getByRole('checkbox').check()
    await form.getByRole('button',{name:/Match/}).click()
    await expect(page.locator('.allocation details[open]')).toHaveCount(2-i)
  }
  await button(page,'Generate proposal').focus()
  await page.keyboard.press('Enter')
}
test('coordinator previews, protects and inspects six shares',async({page},info)=>{
  test.setTimeout(120000)
  await login(page,'coordinator')
  await proposal(page)
  await expect(page.locator('.al-provider')).toHaveCount(6)
  for(const n of ['4,000','3,500','2,500','4,200','2,800','2,000']){
    await expect(page.locator('.al-provider').getByText('NPR '+n,{exact:true})).toHaveCount(1)
  }
  await expect(page.locator('.al-totals')).toContainText('NPR 19,000')
  const split=page.locator('.al-breakdown')
  await expect(split.locator('li')).toHaveCount(6)
  await expect(split).toContainText('Artisan A × 8')
  await expect(split).toContainText('Artisan B × 7')
  await expect(split).toContainText('Artisan C × 5')
  await expect(split.locator('.al-gap')).toHaveCount(0)
  await expect(page.getByText('NPR 950 per traveller')).toBeVisible()
  await check(page)
  await split.screenshot({path:info.outputPath('allocation.jpg'),type:'jpeg',quality:90})
  await page.screenshot({path:info.outputPath('proposal.png'),fullPage:true})
  await split.getByRole('link',{name:/Handmade bag/}).press('Enter')
  await expect(page.locator('.rq-box:target h2')).toHaveText('Handmade bag')
  await page.setViewportSize({width:320,height:810})
  await button(page,'नेपाली').click()
  await check(page)
  await button(page,'EN (English)').click()
  await button(page,'Approve and hold').click()
  await expect(page.getByText(/Held until/)).toHaveCount(6)
  await page.reload()
  await expect(page.getByText(/Held until/)).toHaveCount(6)
  await check(page)
  await page.getByRole('link',{name:/Allocation history/}).click()
  await expect(page.locator('.rq-line').first()).toContainText('Held')
  await check(page)
})
test('assisted pause and replacement preserve five held shares',async({page})=>{
  test.setTimeout(120000)
  await login(page,'coordinator')
  async function participation(name,action){
    await page.goto('/coordinator')
    const summary=page.locator('summary').filter({hasText:new RegExp('^'+name+'\\s*·')})
    await expect(summary).toHaveCount(1)
    await summary.click()
    const section=summary.locator('..')
    await button(section,action).click()
    await expect(button(section,'Resume all dates')).toHaveCount(action==='Resume all dates'?0:1)
  }
  await participation('Artisan C','Pause participation')
  await proposal(page)
  await expect(page.getByText(/5 still needed/)).toBeVisible()
  await expect(page.locator('.al-gap')).toHaveText('Unassigned · 5')
  await expect(button(page,'Approve and hold')).toHaveCount(0)
  await check(page)
  await button(page,'Hold available portion only').click()
  await expect(page.getByText(/Held until/)).toHaveCount(5)
  await participation('Artisan D','Resume all dates')
  await open(page)
  await button(page,'Recalculate').click()
  await expect(button(page,'Approve and hold')).toBeVisible()
  await expect(page.locator('.al-provider')).toHaveCount(6)
  await expect(page.locator('.al-provider').getByText('Artisan D')).toHaveCount(1)
  await expect(page.locator('.al-gap')).toHaveCount(0)
  await expect(page.locator('.al-split li')).toHaveCount(6)
  await expect(page.locator('.al-split li').filter({hasText:'Artisan D × 5'})).toContainText('Proposed')
  await page.goto('/coordinator')
  await page.getByRole('link',{name:'Rotation and holds'}).click()
  await expect(page.getByText('Artisan A',{exact:false}).first()).toBeVisible()
  await check(page)
  await page.goto('/coordinator')
  await page.getByRole('link',{name:'Offering specifications'}).click()
  await expect(page.locator('.allocation h2').first()).toBeVisible()
  await check(page)
})
