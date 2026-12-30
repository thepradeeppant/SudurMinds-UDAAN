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
from test_allocation import Allocation
from test_workflows import group,individual,administrator
from backend.app.security import now
logging.getLogger('werkzeug').setLevel(logging.ERROR)
app=create_app()
assert app.testing
with app.app_context():
    scenario=input()
    if scenario=="group":
        f=group(Allocation(Order(fixture_data(app))))
        for i in f.w["items"]:
            if i["name"]!="Artisan C": f.respond(i)
    else:
        f=individual(fixture_data(app))
        for i in f.w["items"][1:]: f.respond(i)
        administrator(app)
    with get_db():
        execute("UPDATE users SET password_hash=? WHERE email IN ('coordinator-a@example.invalid','visitor@example.invalid','provider-a@example.invalid','reviewer@example.invalid')",hash_password(input()))
with make_server("127.0.0.1",5011,app) as server:
    Thread(target=server.serve_forever,daemon=True).start()
    print("ready",flush=True)
    try:
        while input()=="advance":
            with app.app_context(),get_db():
                execute("UPDATE reservations SET start_at=?,end_at=?",(now()-60),now()+1200)
                execute("UPDATE booking_workflows SET starts=?",now()-60)
            print("advanced",flush=True)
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
  await page.locator('[name=identifier]').fill(role+'@example.invalid')
  await page.locator('[name=password]').fill(pwd)
  await button(page,'Sign in').click()
  await expect(page).toHaveURL(/account$/)
}
const button=(p,name)=>p.getByRole('button',{name,exact:typeof name==='string'})
let server,exit
test.beforeEach(async({page},info)=>{
  page.setDefaultTimeout(15000)
  test.setTimeout(150000)
  const env={...process.env,APP_ENV:'testing'}
  delete env.SQLITE_DATABASE_PATH
  delete env.SECRET_KEY
  server=spawn(python,['-c',fixture],{cwd:root,env,stdio:['pipe','pipe','inherit']})
  exit=once(server,'exit')
  server.stdin.write((info.title.includes('group')?'group':'single')+'\n'+pwd+'\n')
  await Promise.race([once(server.stdout,'data'),exit.then(()=>{throw new Error('Fixture failed')})])
})
test.afterEach(async()=>{
  if(server.exitCode===null)server.stdin.end('\n')
  await exit
})


async function openTask(page,path){
  await page.goto(path)
  await page.locator('.wf-card h2 a').first().click()
  await expect(page.locator('.wf h1')).toBeVisible()
}
async function confirm(page,visitor){
  await page.getByLabel(/I verified all responses/).check()
  await button(page,'Verify coverage').click()
  await expect(page.locator('.wf-status').first()).toHaveText('Final consent needed')
  await openTask(visitor,'/trips')
  await expect(visitor.locator('.wf-rules')).toBeVisible()
  await visitor.getByLabel(/I reviewed the current/).check()
  await visitor.getByLabel(/I agree to/).check()
  await button(visitor,'Confirm booking').focus()
  await visitor.keyboard.press('Enter')
  await expect(visitor.locator('.wf-status').first()).toHaveText('Confirmed')
  await page.reload()
  await expect(page.locator('.wf-status').first()).toHaveText('Confirmed')
}
test('group replacement, assisted decision retry and final traveller consent',async({page,browser},info)=>{
  await login(page,'coordinator-a')
  await openTask(page,'/coordinator/operations')
  const visitor=await (await browser.newContext()).newPage()
  await login(visitor,'visitor')
  const card=page.locator('section.wf-card').filter({hasText:'Artisan C'})
  await button(card,'Decline').click()
  await card.getByLabel('Decline reason').selectOption('unavailable')
  await card.getByLabel('Consent reference').fill('demo consent')
  await card.getByRole('checkbox').check()
  await check(page)
  await page.route('**/api/coordinator/tasks/*/assisted-response',async route=>{await route.fetch();await route.abort()},{times:1})
  await button(card,'Confirm decline').click()
  await expect(page.getByText(/No receipt yet/)).toBeVisible()
  await button(card,'Confirm decline').click()
  await expect(page.getByText('5 still needed')).toBeVisible()
  await page.goto('/coordinator')
  const summary=page.locator('summary').filter({hasText:'Artisan D'}).first()
  await summary.click()
  await button(summary.locator('..'),'Resume all dates').click()
  await expect(button(summary.locator('..'),'Resume all dates')).toHaveCount(0)
  await openTask(page,'/coordinator/operations')
  await page.getByText('Manage allocation').click()
  await button(page,'Recalculate').click()
  await button(page,'Approve and hold').click()
  await expect(page.getByText(/Held until/)).toHaveCount(1)
  await page.getByText('Review provider responses').click()
  const d=page.locator('section.wf-card').filter({hasText:'Artisan D'})
  await d.getByLabel('Consent reference').fill('demo replacement')
  await d.getByRole('checkbox').check()
  await button(d,'Accept assignment').click()
  await confirm(page,visitor)
  await visitor.screenshot({path:info.outputPath('confirmed.png'),fullPage:true})
  await visitor.setViewportSize({width:320,height:810})
  await button(visitor,'नेपाली').click()
  await check(visitor)
  await visitor.close()
})
test('individual provider and visitor verify delivery and anonymous feedback',async({page,browser},info)=>{
  await login(page,'provider-a')
  await page.goto('/provider/tasks')
  await expect(page.locator('.wf-card').first()).toContainText('New assignment')
  await expect(page.locator('.wf-action').first()).toContainText('accept or decline')
  await button(page,/^Completed · 0$/).click()
  await expect(page.locator('.view-empty')).toContainText('No tasks in this view')
  await button(page,'Show all').click()
  await expect(page.locator('.wf-card').first()).toContainText('New assignment')
  await check(page)
  await page.screenshot({path:info.outputPath('my-work.png'),fullPage:true})
  await page.locator('.wf-card h2 a').first().click()
  await button(page,'Accept assignment').click()
  await expect(page.locator('.wf-status').first()).toHaveText('Ready to verify')
  const coordinator=await (await browser.newContext()).newPage()
  const visitor=await (await browser.newContext()).newPage()
  await login(coordinator,'coordinator-a')
  await login(visitor,'visitor')
  await openTask(coordinator,'/coordinator/operations')
  await confirm(coordinator,visitor)
  server.stdin.write('advance\n')
  await once(server.stdout,'data')
  for(const p of [page,coordinator]){
    const url=p===page?'/provider/tasks':'/coordinator/operations'
    await p.goto(url)
    if(p===page){
      await expect(p.locator('.wf-card h2 a')).toHaveCount(5)
      const links=await p.locator('.wf-card h2 a').evaluateAll(els=>els.map(e=>e.href))
      for(const link of links){
        await p.goto(link)
        await button(p,/Report delivery|Ready for pickup/).click()
        await expect(button(p,/Report delivery|Ready for pickup/)).toHaveCount(0)
      }
    }else{
      await openTask(p,url)
      for(let i=0;i<2;i++){
        const form=p.locator('form').filter({has:p.getByLabel('Evidence reference')}).first()
        await form.getByLabel('Evidence reference').fill('demo evidence')
        await form.getByRole('button').click()
        await expect(p.getByLabel('Evidence reference')).toHaveCount(1-i)
      }
    }
  }
  await visitor.reload()
  await expect(button(visitor,'Confirm receipt')).toHaveCount(6)
  for(let n=6;n>0;n--){
    await button(visitor,'Confirm receipt').first().click()
    await expect(button(visitor,'Confirm receipt')).toHaveCount(n-1)
  }
  await button(visitor,'Get collection code').click()
  const code=await visitor.locator('.wf-code').innerText()
  await coordinator.reload()
  await coordinator.getByLabel('Collection code').fill(code)
  await button(coordinator,'Verify collection').click()
  await expect(coordinator.locator('.wf-status').first()).toHaveText('Completed')
  await visitor.reload()
  await expect(visitor.locator('.wf-status').first()).toHaveText('Completed')
  await visitor.locator('summary').filter({hasText:/Feedback/}).first().click()
  await visitor.getByLabel('Rating').first().selectOption('5')
  await visitor.getByLabel(/Allow anonymous/).first().check()
  await button(visitor,'Save feedback').click()
  await expect(visitor.getByText(/Awaiting moderation/)).toBeVisible()
  const reviewer=await (await browser.newContext()).newPage()
  await login(reviewer,'reviewer')
  await reviewer.goto('/moderation/feedback')
  await reviewer.getByLabel('Review reason').fill('Approved sample')
  await button(reviewer,'Approve').click()
  await expect(reviewer.getByText(/Published/)).toBeVisible()
  await check(reviewer)
  await Promise.all([coordinator.close(),visitor.close(),reviewer.close()])
})
