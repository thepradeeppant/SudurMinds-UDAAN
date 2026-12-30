import {expect,test} from '@playwright/test'
import {AxeBuilder} from '@axe-core/playwright'
import {spawn} from 'node:child_process'
import {once} from 'node:events'
import {fileURLToPath} from 'node:url'
import path from 'node:path'
import {Buffer} from 'node:buffer'

const root=fileURLToPath(new URL('../../',import.meta.url))
const python=path.join(root,'.venv',process.platform==='win32'?'Scripts/python.exe':'bin/python')
const fixture=`
import sys,os
sys.path.insert(0,"backend/tests")
from threading import Thread
from werkzeug.serving import make_server
from backend.app import create_app
from backend.app.db import execute
from backend.app.validation import hash_password
from test_marketplace import Market
app=create_app()
assert app.testing
with app.app_context():
    m=Market(app)
    m.setup()
    m.publish(m.create())
    m.publish(m.create(True))
    with m.db:
        execute("UPDATE users SET password_hash=? WHERE id in (1,2)",hash_password(os.environ["TEST_SECRET"]))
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
test('browse, filter and manage a fictional artisan with independent review',async({page,browser})=>{
  test.setTimeout(120000)
  const password=crypto.randomUUID()
  const env={...process.env,APP_ENV:'testing',TEST_SECRET:password}
  delete env.SQLITE_DATABASE_PATH
  delete env.SECRET_KEY
  const server=spawn(python,['-c',fixture],{cwd:root,env,stdio:['pipe','pipe','inherit']})
  const exit=once(server,'exit')
  try{
    await Promise.race([once(server.stdout,'data'),exit.then(()=>{throw new Error('Fixture failed')})])
    await page.goto('/explore')
    await expect(page.locator('.offer')).toHaveCount(2)
    await check(page)
    await page.screenshot({path:test.info().outputPath('explore.png'),fullPage:true})
    await page.setViewportSize({width:320,height:800})
    await page.locator('summary').click()
    await check(page)
    await page.getByLabel('Category').selectOption('product')
    await page.getByRole('button',{name:'Search',exact:true}).click()
    await expect(page.locator('.offer')).toHaveCount(1)
    await page.getByRole('link',{name:'Bamboo basket'}).click()
    await expect(page.getByText(/Community desk/)).toBeVisible()
    await check(page)
    await page.getByRole('button',{name:'नेपाली'}).click()
    await check(page)
    await page.screenshot({path:test.info().outputPath('detail-ne.png'),fullPage:true})
    await page.getByRole('link',{name:/Demo valley/}).click()
    await expect(page.locator('.offer')).toHaveCount(2)
    await check(page)
    const login=async role=>{
      const context=await browser.newContext({viewport:{width:390,height:820}})
      const p=await context.newPage()
      await p.goto('/login')
      await p.locator('[name=identifier]').fill(role+'@example.invalid')
      await p.locator('[name=password]').fill(password)
      await p.getByRole('button',{name:'Sign in',exact:true}).click()
      await expect(p).toHaveURL(/account$/)
      return p
    }
    const staff=await login('local')
    await staff.goto('/meeting-points/east')
    await staff.getByText('New meeting point').click()
    for(const [name,value] of Object.entries({name_en:'Practice hall',name_ne:'नमुना',latitude:28.72,longitude:80.13,
      accuracy_metres:30,access_notes:'Fictional entrance',source_reference:'Practice',consent_reference:'Example',days:30}))
      await staff.locator('[name='+name+']').fill(String(value))
    await staff.getByLabel('Car access').check()
    await check(staff)
    await staff.getByRole('button',{name:'Save draft'}).click()
    await staff.getByText('Practice hall · Draft').click()
    await staff.getByRole('button',{name:'Submit for review'}).click()
    await staff.getByText('Practice hall · Pending review').click()
    await expect(staff.getByRole('button',{name:'Verify point'})).toHaveCount(0)
    await staff.goto('/coordinator')
    await staff.getByText(/Private artisan · Verified/).click()
    await staff.getByRole('link',{name:'Manage listings'}).click()
    await staff.getByText('Create listing',{exact:true}).click()
    await staff.getByRole('combobox',{name:'Category'}).selectOption('product')
    await check(staff)
    await staff.locator('input[name=c_title]').first().fill('Practice bowl')
    await staff.locator('input[name=c_description]').first().fill('Fictional example')
    for(const [key,value] of Object.entries({price:'325.50',point:'Demo desk',instructions:'Collect here'}))
      await staff.locator('[name='+key+']').first().fill(value)
    await staff.getByRole('button',{name:'Save draft'}).click()
    const open=()=>staff.getByText(/Practice bowl · /).click()
    await open()
    await staff.getByText('Availability and stock',{exact:true}).first().click()
    await staff.locator('[name=resource]').first().fill('Desk two')
    await staff.locator('[name=first]').first().fill(new Date(Date.now()+864000000).toISOString().slice(0,10))
    await staff.locator('[name=start]').first().fill('10:00')
    await staff.locator('[name=end]').first().fill('11:00')
    // The button changes its label while busy. Wait for the refreshed listing itself.
    const refreshed=staff.waitForResponse(r=>r.request().method()==='GET'&&r.url().endsWith('/listings')&&r.ok())
    await staff.getByRole('button',{name:'Add time slot'}).click()
    const refreshedData=await (await refreshed).json()
    expect(refreshedData.listings.find(x=>x.content.title==='Practice bowl').slots.length).toBe(1)
    await expect(staff.locator('[name=resource]').first()).toBeHidden()
    await open()
    await staff.locator('summary').filter({hasText:'Submit for review'}).first().click()
    await staff.locator('[name=pickup]').first().fill('demo')
    await staff.locator('[name=provider]').first().fill('demo')
    await staff.locator('[name=confirmed]').first().check()
    await staff.getByRole('button',{name:'Submit for review'}).click()
    await expect(staff.getByText(/Practice bowl · Pending review/)).toBeVisible()
    const reviewer=await login('admin')
    await reviewer.goto('/meeting-points/east')
    await reviewer.getByText('Practice hall · Pending review').click()
    await reviewer.locator('[name=checked]').check()
    await reviewer.getByRole('button',{name:'Verify point'}).click()
    await expect(reviewer.getByText('Practice hall · Verified')).toBeVisible()
    await reviewer.goto('/reviews/east')
    await reviewer.getByText(/Practice bowl · Pending review/).click()
    await check(reviewer)
    await reviewer.locator('[name=checked]').check()
    await reviewer.getByRole('button',{name:'Publish',exact:true}).click()
    await expect(reviewer.getByText(/Practice bowl · Published/)).toBeVisible()
    await page.goto('/explore?q=bowl')
    await expect(page.getByRole('link',{name:'Practice bowl'})).toBeVisible()
    await expect(page.getByText('Out of stock')).toBeVisible()
    await staff.goto('/coordinator')
    await staff.getByText(/Private artisan · Verified/).click()
    await staff.getByRole('link',{name:'CSV preview'}).click()
    await staff.locator('[name=source]').fill('practice')
    const href=await staff.getByRole('link',{name:'Download CSV header'}).getAttribute('href')
    const header=decodeURIComponent(href.split(',')[1])
    const row='id1,Trial class,Practice,en,workshop,person,125,no,5,1,30,1,0,,,,,2025-01-01,pending\n'
    const preview=async rows=>{
      await staff.locator('[name=file]').setInputFiles({name:'demo.csv',mimeType:'text/csv',buffer:Buffer.from(header+rows)})
      await staff.getByRole('button',{name:'Preview',exact:true}).click()
    }
    await preview(row+row)
    await expect(staff.getByText(/duplicate · duplicate/)).toBeVisible()
    await expect(staff.getByRole('button',{name:'Create drafts'})).toHaveCount(0)
    await preview(row)
    await expect(staff.getByRole('button',{name:'Create drafts'})).toBeVisible()
    await check(staff)
    staff.once('dialog',dialog=>dialog.accept())
    await staff.getByRole('button',{name:'Create drafts'}).click()
    await expect(staff.getByText(/Drafts created · 1/)).toBeVisible()
    await page.goto('/explore?q=Trial')
    await expect(page.getByText(/No matching offerings/)).toBeVisible()
    await staff.context().close()
    await reviewer.context().close()
  } finally {
    if(server.exitCode===null)server.stdin.end('\n')
    await exit
  }
})
