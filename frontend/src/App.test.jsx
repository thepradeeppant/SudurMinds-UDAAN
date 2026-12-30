import * as matchers from '@testing-library/jest-dom/matchers'
import { cleanup, render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, expect, it, vi } from 'vitest'
import App from './App'
import { categories } from './services/marketplace'

expect.extend(matchers)
vi.mock('./services/auth', async (load) => ({
  ...await load(),
  api: async () => null,
}))
const ok = () => Response.json({ status: 'ok', database: 'connected' })

afterEach(() => {
  cleanup()
  vi.unstubAllGlobals()
})

it('links each home shortcut to its category and closes the menu with Escape', async () => {
  vi.stubGlobal('fetch', vi.fn().mockResolvedValue(ok()))
  const user = userEvent.setup()
  render(<App />)
  await screen.findByText('Connected')
  for (const [category, [label]] of Object.entries(categories)) {
    expect(screen.getByRole('link', { name: label })).toHaveAttribute('href', '/explore?category=' + category)
  }
  const menu = screen.getByRole('button', {name:'Menu'})
  await user.click(menu)
  expect(menu).toHaveAttribute('aria-expanded', 'true')
  await user.tab()
  await user.keyboard('{Escape}')
  expect(menu).toHaveFocus()
  expect(menu).toHaveAttribute('aria-expanded', 'false')
})

it('shows the initial state and checks the API', async () => {
  const request = vi.fn().mockResolvedValue(ok())
  vi.stubGlobal('fetch', request)
  render(<App />)
  expect(screen.getByRole('status')).toHaveTextContent('Connecting')
  expect(await screen.findByText('Connected')).toBeVisible()
  expect(request).toHaveBeenCalledWith('/api/health', expect.any(Object))
})

it.each([new Response('', { status: 503 }), Response.json({}), new Response('oops')])(
  'treats an unhealthy or invalid response as offline',
  async response => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(response))
    render(<App />)
    expect(await screen.findByRole('button', { name: 'Try again' })).toBeVisible()
  },
)

it('keeps the selected language on keyboard retry and restores focus', async () => {
  const user = userEvent.setup()
  vi.stubGlobal('fetch', vi.fn().mockRejectedValueOnce(new Error()).mockResolvedValue(ok()))
  render(<App />)
  await user.click(screen.getByRole('button', { name: 'नेपाली' }))
  const retry = await screen.findByRole('button', { name: 'फेरि प्रयास गर्नुहोस्' })
  retry.focus()
  await user.keyboard('{Enter}')
  expect(await screen.findByText('जडान भयो')).toHaveFocus()
  expect(document.documentElement).toHaveAttribute('lang', 'ne')
})
