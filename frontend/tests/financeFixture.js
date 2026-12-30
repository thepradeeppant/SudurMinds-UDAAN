import {test as base,expect} from '@playwright/test'
import {AxeBuilder} from '@axe-core/playwright'
import {spawn} from 'node:child_process'
import {once} from 'node:events'
import {fileURLToPath} from 'node:url'
import path from 'node:path'
const root=fileURLToPath(new URL('../../',import.meta.url))
const python=path.join(root,'.venv',process.platform==='win32'?'Scripts/python.exe':'bin/python')
const script=`
import sys,logging
sys.path.insert(0,"backend/tests")
from werkzeug.serving import make_server
from backend.app import create_app
from backend.app.db import get_db,execute
from backend.app.validation import hash_password
from test_itinerary_demo import fixture_data
from test_earnings_demo import seed
from threading import Thread
logging.getLogger('werkzeug').setLevel(logging.ERROR)
app=create_app()
assert app.testing
with app.app_context():
    fixture_data(app)
    if sys.argv[1]=='regional':
        from test_regional_routes import load_region
        load_region(app)
    else:
        seed(app)
    with get_db():
        execute("UPDATE users SET password_hash=? WHERE email LIKE '%@example.invalid'",hash_password(input()))
with make_server("127.0.0.1",5011,app) as server:
    Thread(target=server.serve_forever,daemon=True).start()
    print("ready",flush=True)
    input()
    server.shutdown()
    app.extensions["test_directory"].cleanup()
`
export const test=base.extend({
 signIn:async({browser},use,info)=>{
  const pwd=crypto.randomUUID()
  const env={...process.env,APP_ENV:'testing',PAYMENT_SIMULATION_ENABLED:'true'}
  delete env.SQLITE_DATABASE_PATH
  delete env.SECRET_KEY
  const server=spawn(python,['-c',script,info.file.endsWith('regional.spec.js')?'regional':'base'],{cwd:root,env,stdio:['pipe','pipe','inherit']})
  const exit=once(server,'exit')
  const contexts=[]
  try{
   server.stdin.write(pwd+'\n')
   await Promise.race([once(server.stdout,'data'),exit.then(()=>{throw Error('fixture failed')})])
   await use(async(role,route)=>{
    const context=await browser.newContext()
    contexts.push(context)
    const page=await context.newPage()
    await page.goto('/login')
    await page.locator('[name=identifier]').fill(role+'@example.invalid')
    await page.locator('[name=password]').fill(pwd)
    await page.getByRole('button',{name:'Sign in'}).click()
    await expect(page).toHaveURL(/account$/)
    await page.goto(route)
    return page
   })
  } finally {
   for(const c of contexts)await c.close()
   if(server.exitCode===null)server.stdin.end('\n')
   await exit
  }
 }
})
export async function check(page){
 const r=await new AxeBuilder({page}).withTags(['wcag2a','wcag2aa','wcag21aa','wcag22aa']).analyze()
 expect(r.violations.map(v=>[v.id,v.nodes.map(n=>n.target)])).toEqual([])
 expect(await page.locator('html').evaluate(el=>el.scrollWidth<=el.clientWidth)).toBe(true)
}
