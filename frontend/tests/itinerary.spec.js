import {expect,test} from '@playwright/test'
import {PDFDocument} from 'pdf-lib'
import {readFile} from 'node:fs/promises'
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
from test_itinerary_demo import fixture_data
logging.getLogger('werkzeug').setLevel(logging.ERROR)
app=create_app()
assert app.testing
with app.app_context():
    fixture_data(app)
with make_server("127.0.0.1",5011,app) as server:
    Thread(target=server.serve_forever,daemon=True).start()
    print("ready",flush=True)
    try:
        while input()=="price":
            with app.app_context(),get_db():
                execute("UPDATE listings SET price=39000 WHERE id=(SELECT listing_id FROM listing_planning_details WHERE fixture='lunch')")
            print("changed",flush=True)
    finally:
        server.shutdown()
        app.extensions["test_directory"].cleanup()
`
async function check(page){
  const {violations}=await new AxeBuilder({page}).withTags(['wcag2a','wcag2aa','wcag21aa','wcag22aa']).analyze()
  expect(violations.map(v=>[v.id,v.nodes.map(n=>n.target)])).toEqual([])
  expect(await page.locator('html').evaluate(el=>el.scrollWidth<=el.clientWidth)).toBe(true)
}
test('road comparison, edit, save, reload, price acknowledgement and alternatives',async({page},info)=>{
  test.setTimeout(120000)
  const env={...process.env,APP_ENV:'testing'}
  delete env.SQLITE_DATABASE_PATH
  delete env.SECRET_KEY
  const server=spawn(python,['-c',fixture],{cwd:root,env,stdio:['pipe','pipe','inherit']})
  const exit=once(server,'exit')
  const btn=name=>page.getByRole('button',{name,exact:typeof name==='string'})
  const amount=page.locator('.cost-box strong')
  try{
    await Promise.race([once(server.stdout,'data'),exit.then(()=>{throw new Error('Fixture failed')})])
    await page.setViewportSize({width:1320,height:940})
    await page.goto('/plan')
    await page.getByText('View the public road check').click()
    await expect(page.getByText(/3 min 7 sec/)).toBeVisible()
    await page.locator('.corridor').screenshot({path:info.outputPath('corridor.png')})
    await page.getByRole('link',{name:/Try the itinerary demo/}).click()
    await btn(/Open sample itinerary/).click()
    await expect(amount).toHaveText('NPR 4,250')
    const download=async lang=>{
      const ready=page.waitForEvent('download')
      await page.locator('.trip-heading button').click()
      const file=await ready
      expect(file.suggestedFilename().endsWith('-'+lang+'.pdf')).toBe(true)
      const pdf=await PDFDocument.load(await readFile(await file.path()))
      expect(pdf.getPageCount()).toBeGreaterThanOrEqual(2)
      expect(pdf.getTitle()).toContain('Sajha Yatra')
    }
    await download('en')
    await expect(page.locator('.day-map .visit-list')).toContainText('Reed Valley')
    await expect(page.locator('.day-map .route-pin.end')).toHaveText('A')
    await expect(page.locator('.impact-box strong')).toHaveText('NPR 3,250')
    await check(page)
    await page.screenshot({path:info.outputPath('itinerary.png'),fullPage:true})
    const workshop=page.locator('.event').filter({hasText:'Artisan workshop'})
    await workshop.getByRole('button',{name:'Lock',exact:true}).click()
    await workshop.getByRole('button',{name:'Unlock'}).click()
    await workshop.getByRole('button',{name:'Remove',exact:true}).click()
    await expect(amount).toHaveText('NPR 3,850')
    await expect(page.locator('.impact-box strong')).toHaveText('NPR 2,850')
    await btn('Day 2').click()
    await expect(page.locator('.day-map .route-pin.end')).toHaveText('B')
    await expect(page.locator('.day-map')).toContainText('Checkout')
    await expect(page.getByText('Local breakfast')).toBeVisible()
    await page.setViewportSize({width:320,height:750})
    await btn('नेपाली').click()
    await download('ne')
    await check(page)
    await btn('EN (English)').click()
    await page.getByRole('link',{name:/Sign in to save/}).click()
    await page.getByRole('link',{name:'Create account'}).click()
    await page.locator('[name=display_name]').fill('Demo traveller')
    await page.locator('[name=identifier]').fill('trip@example.invalid')
    await page.locator('[name=password]').fill(crypto.randomUUID())
    await btn('Create account').click()
    await expect(page).toHaveURL(/itinerary\/edit$/)
    await expect(amount).toHaveText('NPR 3,850')
    await btn('Save itinerary').click()
    await expect(page).toHaveURL(/itineraries\//)
    await expect(page.locator('.day-map .route-pin:not(.end)')).toHaveCount(1)
    await expect(amount).toHaveText('NPR 3,850')
    const changed=once(server.stdout,'data')
    server.stdin.write('price\n')
    await changed
    await page.reload()
    await expect(amount).toHaveText('NPR 3,890')
    await expect(page.getByText('Changes detected')).toBeVisible()
    await btn('Acknowledge changes and save').click()
    await expect(page.getByText('Changes detected')).toHaveCount(0)
    await page.goto('/itineraries')
    await expect(page.getByText('My journey')).toBeVisible()
    await page.goto('/plan')
    await btn(/Find stops/).click()
    await btn('Add stop').first().click()
    await page.getByRole('link',{name:/Create itinerary/}).click()
    await page.getByRole('combobox',{name:'Days'}).selectOption('2')
    for(const label of ['Transport','Park fees','Additional taxes'])await page.getByLabel(label,{exact:true}).fill('0')
    await check(page)
    await btn(/Generate itineraries/).click()
    await expect(page.locator('.compare-card').first()).toBeVisible()
    await expect(page.getByRole('heading',{name:'Compare itineraries'})).toBeVisible()
    await check(page)
    await page.setViewportSize({width:1320,height:900})
    await page.screenshot({path:info.outputPath('comparison.png'),fullPage:true})
  }finally{
    if(server.exitCode===null)server.stdin.end('\n')
    await exit
  }
})
