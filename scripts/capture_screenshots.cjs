// Capture the 5 README/demo screenshots against a live local instance.
//
// Uses the Playwright *library* (not @playwright/test) without adding it as a
// project dependency: `npx playwright` is not enough on its own because the
// simple `playwright screenshot` CLI can't click through a UI flow. Instead
// run it with NODE_PATH pointing at an npx-cached playwright install, e.g.:
//
//   npx --yes -p playwright true   # ensures a cached copy exists
//   NODE_PATH="$(npx --yes -p playwright node -e 'console.log(require.resolve("playwright").replace(/\/index\.js$/, "/.."))')" \
//     node scripts/capture_screenshots.cjs
//
// Run from the repo root. Starts the backend (WEATHER_MODE=offline) and the
// frontend dev server itself, on throwaway ports, and tears both down when
// done (success or failure).
const { spawn } = require('node:child_process')
const path = require('node:path')
const { chromium } = require('playwright')

const REPO_ROOT = path.resolve(__dirname, '..')
const BACKEND_PORT = 8020
const FRONTEND_PORT = 5180
const BACKEND_URL = `http://127.0.0.1:${BACKEND_PORT}`
const FRONTEND_URL = `http://localhost:${FRONTEND_PORT}` // vite binds "localhost", not 127.0.0.1
const ADMIN_TOKEN = 'change-me-demo'
const OUT_DIR = path.join(REPO_ROOT, 'docs', 'screenshots')

function waitForUrl(url, timeoutMs = 30000) {
  const deadline = Date.now() + timeoutMs
  return new Promise((resolve, reject) => {
    const tryOnce = async () => {
      try {
        const resp = await fetch(url)
        if (resp.ok) return resolve()
      } catch {
        // not up yet
      }
      if (Date.now() > deadline) return reject(new Error(`timed out waiting for ${url}`))
      setTimeout(tryOnce, 500)
    }
    tryOnce()
  })
}

// Sets a controlled React input's value the way a real user drag would, so
// React's change handler actually fires (plain `el.value = x` is ignored by
// React's internal value tracker).
async function setRangeValue(page, selector, value) {
  await page.evaluate(
    ({ selector, value }) => {
      const el = document.querySelector(selector)
      const setter = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, 'value').set
      setter.call(el, String(value))
      el.dispatchEvent(new Event('input', { bubbles: true }))
      el.dispatchEvent(new Event('change', { bubbles: true }))
    },
    { selector, value },
  )
}

async function main() {
  const fs = require('node:fs')
  fs.mkdirSync(OUT_DIR, { recursive: true })

  console.log('Starting backend...')
  const backend = spawn(
    path.join(REPO_ROOT, 'backend', '.venv', 'bin', 'uvicorn'),
    ['app.main:app', '--port', String(BACKEND_PORT)],
    {
      cwd: path.join(REPO_ROOT, 'backend'),
      env: { ...process.env, WEATHER_MODE: 'offline', ADMIN_TOKEN, CORS_ORIGINS: FRONTEND_URL },
    },
  )
  backend.on('error', (err) => console.error('backend spawn error', err))

  console.log('Starting frontend...')
  const frontend = spawn(
    'npm',
    ['run', 'dev', '--', '--port', String(FRONTEND_PORT), '--strictPort'],
    {
      cwd: path.join(REPO_ROOT, 'frontend'),
      env: { ...process.env, VITE_API_URL: BACKEND_URL, VITE_ADMIN_TOKEN: ADMIN_TOKEN },
    },
  )
  frontend.on('error', (err) => console.error('frontend spawn error', err))

  let browser
  try {
    await waitForUrl(`${BACKEND_URL}/api/health`)
    await waitForUrl(FRONTEND_URL)
    console.log('Both servers up.')

    browser = await chromium.launch()

    // --- dashboard.png: after a surge at Chungthang, Severe village selected ---
    // Go through the UI's own "Simulate surge" control (defaults to the Chungthang
    // gauge at danger+1.5m) rather than calling the API directly, so the same code
    // path that auto-selects the most-severe village runs.
    const desktop = await browser.newContext({ viewport: { width: 1440, height: 900 } })
    const dashboardPage = await desktop.newPage()
    await dashboardPage.goto(FRONTEND_URL)
    await dashboardPage.waitForSelector('text=Demo controls')
    await dashboardPage.getByRole('button', { name: /Demo controls/ }).click()
    await dashboardPage.getByRole('button', { name: 'Simulate surge' }).click()
    await dashboardPage.waitForTimeout(4500) // staggered per-village animation, ~250ms each
    await dashboardPage.screenshot({ path: path.join(OUT_DIR, 'dashboard.png') })
    console.log('Captured dashboard.png')

    // --- replay.png: replay mode at about 4 Oct 01:00, banner visible ---
    await dashboardPage.getByRole('button', { name: 'Replay Oct 2023' }).click()
    await dashboardPage.waitForSelector('input[aria-label="Replay time"]')
    await setRangeValue(dashboardPage, 'input[aria-label="Replay time"]', 25) // 2023-10-04T01:00
    await dashboardPage.waitForTimeout(300)
    await dashboardPage.screenshot({ path: path.join(OUT_DIR, 'replay.png') })
    console.log('Captured replay.png')
    await dashboardPage.getByRole('button', { name: 'Exit replay' }).click()

    // --- alert-nepali.png: composer open on the नेपाली tab ---
    await dashboardPage.getByRole('tab', { name: 'alerts' }).click()
    await dashboardPage.getByRole('button', { name: 'New alert' }).click()
    await dashboardPage.waitForSelector('text=नेपाली')
    await dashboardPage.getByText('नेपाली', { exact: true }).click()
    await dashboardPage.waitForTimeout(300)
    await dashboardPage.screenshot({ path: path.join(OUT_DIR, 'alert-nepali.png') })
    console.log('Captured alert-nepali.png')
    await dashboardPage.getByRole('button', { name: 'Send alert' }).click()
    await dashboardPage.waitForTimeout(300)
    await desktop.close()

    // --- citizen-mobile.png: Nepali, alert banner, safe/help buttons ---
    const mobile = await browser.newContext({ viewport: { width: 390, height: 844 } })
    const citizenPage = await mobile.newPage()
    await citizenPage.goto(`${FRONTEND_URL}/citizen`)
    await citizenPage.waitForSelector('#village-select')
    await citizenPage.selectOption('#village-select', 'chungthang')
    await citizenPage.waitForTimeout(500)
    await citizenPage.selectOption('#lang-select', 'ne')
    await citizenPage.waitForTimeout(500)
    await citizenPage.screenshot({ path: path.join(OUT_DIR, 'citizen-mobile.png') })
    console.log('Captured citizen-mobile.png')

    // --- citizen-offline.png: offline banner shown ---
    await mobile.setOffline(true)
    await citizenPage.waitForTimeout(500)
    await citizenPage.screenshot({ path: path.join(OUT_DIR, 'citizen-offline.png') })
    console.log('Captured citizen-offline.png')
    await mobile.setOffline(false)
    await mobile.close()

    // Reset demo state
    await fetch(`${BACKEND_URL}/api/admin/reset`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'X-Admin-Token': ADMIN_TOKEN },
      body: JSON.stringify({ clear_activity: true }),
    })
    console.log('Demo reset.')
  } finally {
    if (browser) await browser.close()
    backend.kill()
    frontend.kill()
  }
}

main().catch((err) => {
  console.error(err)
  process.exit(1)
})
