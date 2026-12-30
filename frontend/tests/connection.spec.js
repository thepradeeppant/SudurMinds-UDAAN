import { expect, test } from '@playwright/test'
import { AxeBuilder } from '@axe-core/playwright'
import { spawn } from 'node:child_process'
import { once } from 'node:events'
import { fileURLToPath } from 'node:url'
import path from 'node:path'
import { mkdtemp, rmdir } from 'node:fs/promises'
import os from 'node:os'

const root = fileURLToPath(new URL('../../', import.meta.url))
const python = path.join(root, '.venv', process.platform === 'win32' ? 'Scripts/python.exe' : 'bin/python')
const url = 'http://127.0.0.1:5011/api/health'

// Use a disposable API process. A newline on stdin ends it cleanly on Windows too.
const fixture = `
from threading import Thread
from werkzeug.serving import make_server
from backend.app import create_app
from backend.app.migrations import upgrade
app = create_app()
with app.app_context():
    upgrade()
    import os
    if os.getenv("ROLE_TEST"):
        from backend.app.db import execute, get_db, uid
        from backend.app.validation import hash_password
        with get_db():
            execute("INSERT INTO communities(public_id,name_en,name_ne,district) VALUES('pilot','Test valley','नमुना','Demo')")
            for role in ['administrator','local','owner']:
                execute("INSERT INTO users(public_id,display_name,email,password_hash,is_admin) VALUES(?,?,?,?,?)",
                    uid(),role,role+"@example.invalid",hash_password(os.environ["ROLE_TEST"]),role=="administrator")
            execute("INSERT INTO memberships(public_id,user_id,community_id,role,status) VALUES(?,2,1,'coordinator','active')",uid())
with make_server("127.0.0.1", 5011, app) as server:
    Thread(target=server.serve_forever, daemon=True).start()
    print("ready", flush=True)
    try:
        input()
    finally:
        server.shutdown()
        app.extensions["test_directory"].cleanup()
`

async function startApi(temp,password) {
  const env = { ...process.env, APP_ENV: 'testing', TMPDIR: temp, TMP: temp, TEMP: temp }
  delete env.SQLITE_DATABASE_PATH
  delete env.SECRET_KEY
  if(password) env.ROLE_TEST=password
  else delete env.ROLE_TEST
  const child = spawn(python, ['-c', fixture], { env, cwd: root, stdio: ['pipe', 'pipe', 'inherit'] })
  const [line] = await Promise.race([
    once(child.stdout, 'data'),
    once(child, 'exit').then(() => { throw new Error('Test API failed to bind port 5011') }),
  ])
  expect(line.toString().trim()).toBe('ready')
  return async () => {
    const exit = once(child, 'exit')
    child.stdin.end('\n')
    expect((await exit)[0]).toBe(0)
  }
}

async function checkPage(page) {
  const { violations } = await new AxeBuilder({ page })
    .withTags(['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa']).analyze()
  expect(violations.map(v => [v.id, v.nodes.map(n => n.target)])).toEqual([])
  expect(await page.locator('html').evaluate(el => el.scrollWidth <= el.clientWidth)).toBe(true)
}

test('live API, accessible outage, keyboard retry and bilingual layout', async ({ page, request }) => {
  test.setTimeout(90000)
  const temp = await mkdtemp(path.join(os.tmpdir(), 'sajha-browser-'))
  let stop
  try {
    stop = await startApi(temp)
    const response = await request.get(url)
    expect(response.status()).toBe(200)
    expect(await response.json()).toEqual({ status: 'ok', database: 'connected' })
    await page.goto('/')
    const status = page.getByRole('status')
    await expect(status).toHaveText('Connected')
    const originalPage = await page.locator('html').elementHandle()
    for (const width of [320, 375, 768, 1024, 1440]) {
      await page.setViewportSize({ width, height: width > 900 ? 900 : 812 })
      await checkPage(page)
    }
    const largeText = await page.addStyleTag({ content: 'body { zoom: 200% }' })
    await checkPage(page)
    await largeText.evaluate(el => el.remove())
    await page.setViewportSize({ width: 375, height: 812 })
    await stop()
    stop = undefined
    await expect(status).toContainText('Disconnected', { timeout: 17000 })
    await checkPage(page)
    const retry = page.getByRole('button', { name: 'Try again' })
    await page.keyboard.press('Tab')
    await expect(retry).toBeFocused()
    await page.keyboard.press('Enter')
    await expect(retry).toHaveAttribute('aria-disabled', 'false')
    await page.getByRole('button', { name: 'नेपाली' }).click()
    await expect(page.locator('html')).toHaveAttribute('lang', 'ne')
    await checkPage(page)
    stop = await startApi(temp)
    await page.getByRole('button', { name: 'फेरि प्रयास गर्नुहोस्' }).focus()
    await page.keyboard.press('Enter')
    await expect(status).toHaveText('जडान भयो')
    await expect(status).toBeFocused()
    expect(await originalPage.evaluate(node => node.isConnected)).toBe(true)
    await checkPage(page)
  } finally {
    if (stop) await stop()
    await rmdir(temp)
  }
})

test('traveller enrollment, persistent session, recovery and logout', async ({page})=>{
  test.setTimeout(65000)
  const temp=await mkdtemp(path.join(os.tmpdir(),'sajha-traveller-'))
  const stop=await startApi(temp)
  try {
    const identifier='fixture@example.invalid'
    const password=crypto.randomUUID()
    const button=name=>page.getByRole('button',{name,exact:true})
    const link=name=>page.getByRole('link',{name,exact:true})
    const field=name=>page.locator('input[name="'+name+'"]')
    await page.goto('/')
    await page.setViewportSize({width:375,height:812})
    await link('Create account').click()
    await checkPage(page)
    await field('display_name').fill('Fixture')
    await field('identifier').fill(identifier)
    await field('password').fill(password)
    await button('Create account').click()
    await expect(page).toHaveURL(/\/account$/)
    await expect(field('display_name')).toHaveValue('Fixture')
    await expect(page.locator('code')).toHaveCount(0)
    await page.reload()
    await expect(field('display_name')).toHaveValue('Fixture')
    await checkPage(page)
    await page.goto('/admin')
    await expect(page).toHaveURL(/\/account$/)
    const menu=button('Account menu')
    await expect(menu).toHaveAttribute('aria-expanded','false')
    await menu.click()
    await checkPage(page)
    await link('Security').click()
    await expect(menu).toHaveAttribute('aria-expanded','false')
    await checkPage(page)
    const recovery=page.locator('details').filter({hasText:'Get recovery codes'})
    await recovery.locator('summary').click()
    await recovery.locator('input[name=current_password]').fill(password)
    await button('Generate codes').click()
    await expect(page.locator('code')).toHaveCount(6)
    const code=await page.locator('code').first().innerText()
    await button('Continue').click()
    await menu.click()
    page.once('dialog',d=>d.dismiss())
    await button('Sign out').click()
    await expect(page).toHaveURL(/security$/)
    page.once('dialog',d=>d.accept())
    await button('Sign out').click()
    await expect(page).toHaveURL(/\/$/)
    await page.goto('/login')
    await checkPage(page)
    await link('Forgot password?').click()
    await expect(page.getByRole('heading',{name:'Recover account'})).toBeVisible()
    await field('identifier').fill(identifier)
    await field('code').fill(code)
    const fresh=crypto.randomUUID()
    await field('password').fill(fresh)
    await button('Reset password').click()
    await expect(page.getByText('Password changed. Sign in again.')).toBeVisible()
    await link('Return to sign in').click()
    await expect(page.getByRole('heading',{name:'Welcome back'})).toBeVisible()
    await field('identifier').fill(identifier)
    await field('password').fill(fresh)
    await button('Sign in').click()
    await expect(page).toHaveURL(/\/account$/)
    await button('नेपाली').click()
    await expect(page.getByRole('heading',{name:'मेरो प्रोफाइल'})).toBeVisible()
    await checkPage(page)
    await button('खाता मेनु').click()
    page.once('dialog',d=>d.accept())
    await button('लग आउट').click()
    await expect(page).toHaveURL(/\/$/)
  } finally {
    await stop()
    await rmdir(temp)
  }
})

test('role navigation, local enrollment and immediate delegation revocation', async ({browser})=>{
  test.setTimeout(95000)
  const temp=await mkdtemp(path.join(os.tmpdir(),'sajha-roles-'))
  const password=crypto.randomUUID()
  const stop=await startApi(temp,password)
  const login=async role=>{
    const context=await browser.newContext({viewport:{width:1180,height:800}})
    const page=await context.newPage()
    await page.goto('/login')
    await page.locator('input[name=identifier]').fill(role+'@example.invalid')
    await page.locator('input[name=password]').fill(password)
    await page.getByRole('button',{name:'Sign in',exact:true}).click()
    await expect(page).toHaveURL(/\/account$/)
    return page
  }
  try {
    const admin=await login('administrator')
    await admin.getByRole('link',{name:'Administration'}).click()
    await expect(admin.getByText('Platform accounts')).toBeVisible()
    await checkPage(admin)
    await admin.getByRole('link',{name:'Activity log'}).click()
    await expect(admin.locator('.audit').first()).toBeVisible()
    await checkPage(admin)
    const coord=await login('local')
    await coord.getByRole('link',{name:'Coordination'}).click()
    await expect(coord.getByText('Add assisted provider')).toBeVisible()
    await checkPage(coord)
    const owner=await login('owner')
    await owner.getByRole('link',{name:'Memberships'}).click()
    await owner.getByRole('textbox',{name:'Provider name'}).fill('Test guide')
    await owner.getByRole('checkbox').check()
    await owner.getByRole('button',{name:'Submit application'}).click()
    await expect(owner.getByText(/Provider · Pending/)).toBeVisible()
    await coord.reload()
    await coord.getByText(/Test guide · Pending/).click()
    coord.once('dialog',d=>d.accept())
    await coord.getByRole('button',{name:'Verify provider'}).click()
    await expect(coord.getByText(/Test guide · Verified/)).toBeVisible()
    await owner.reload()
    await owner.getByRole('link',{name:'My services'}).click()
    await owner.getByRole('textbox',{name:'Consent reference'}).fill('fixture')
    await owner.locator('input[name=current_password]').fill(password)
    await owner.getByRole('button',{name:'Grant access'}).click()
    await expect(owner.getByRole('button',{name:'Revoke',exact:true})).toBeVisible()
    await checkPage(owner)
    await coord.reload()
    await coord.getByText(/Test guide · Verified/).click()
    await expect(coord.getByRole('button',{name:'Save name'})).toBeVisible()
    owner.once('dialog',d=>d.accept())
    await owner.getByRole('button',{name:'Revoke',exact:true}).click()
    await expect(owner.getByRole('button',{name:'Revoke',exact:true})).toHaveCount(0)
    await coord.getByRole('button',{name:'Save name'}).click()
    await expect(coord.getByRole('alert')).toBeVisible()
    for(const page of [admin,coord,owner])await page.context().close()
  } finally {
    await stop()
    await rmdir(temp)
  }
})
