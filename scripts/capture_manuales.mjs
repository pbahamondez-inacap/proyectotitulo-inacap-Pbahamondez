const playwrightPath = process.env.PLAYWRIGHT_CORE || 'playwright-core'
const { chromium } = await import(playwrightPath)
import fs from 'node:fs'

const BASE = 'http://127.0.0.1:5173'
const OUT = process.argv[2]
fs.mkdirSync(OUT, { recursive: true })

const browser = await chromium.launch({ headless: true })
const context = await browser.newContext({
  viewport: { width: 1440, height: 900 },
  deviceScaleFactor: 2,
  locale: 'es-CL',
  colorScheme: 'light',
  reducedMotion: 'reduce',
})
const page = await context.newPage()
page.on('console', (m) => { if (m.type() === 'error') console.log('console.error:', m.text()) })

async function settle() {
  await page.waitForLoadState('networkidle').catch(() => {})
  await page.evaluate(() => document.fonts?.ready).catch(() => {})
  await page.waitForTimeout(700)
}

async function shot(name, fullPage = false) {
  await settle()
  const path = `${OUT}/${name}.png`
  await page.screenshot({ path, fullPage, animations: 'disabled' })
  console.log('saved', path)
}

async function login(user, pass) {
  await page.goto(`${BASE}/login`, { waitUntil: 'domcontentloaded' })
  await settle()
  await page.fill('#username', user)
  await page.fill('#password', pass)
  await page.click('button.login-submit')
  await page.waitForLoadState('networkidle').catch(() => {})
  await page.waitForTimeout(1200)
}

// ---------- Público ----------
await page.goto(`${BASE}/login`, { waitUntil: 'domcontentloaded' })
await shot('01-login')

await page.goto(`${BASE}/reportar`, { waitUntil: 'domcontentloaded' })
await shot('02-reportar-publico', true)

await page.goto(`${BASE}/reportar/seguimiento`, { waitUntil: 'domcontentloaded' })
await shot('03-seguimiento-publico')

// ---------- Encargado ----------
await login('miguel.godoy', 'demo123')
console.log('after login url:', page.url())

await page.goto(`${BASE}/dashboard`, { waitUntil: 'domcontentloaded' })
await shot('04-dashboard', true)

await page.goto(`${BASE}/controles`, { waitUntil: 'domcontentloaded' })
await shot('05-controles')
await page.click('text=+ Nuevo control')
await shot('06-controles-nuevo')
await page.keyboard.press('Escape')
await page.waitForTimeout(300)
const evBtn = page.locator('button:has-text("Evidencias")').first()
if (await evBtn.count()) {
  await evBtn.click()
  await shot('07-controles-evidencias')
  await page.keyboard.press('Escape')
  await page.waitForTimeout(300)
}

await page.goto(`${BASE}/incidentes`, { waitUntil: 'domcontentloaded' })
await shot('08-incidentes')
await page.click('text=+ Nuevo incidente')
await shot('09-incidentes-nuevo')
await page.keyboard.press('Escape')
await page.waitForTimeout(300)
await page.click('text=Importar CSV')
await shot('10-incidentes-importar')
await page.keyboard.press('Escape')
await page.waitForTimeout(300)

await page.goto(`${BASE}/terceros`, { waitUntil: 'domcontentloaded' })
await shot('11-terceros')

await page.goto(`${BASE}/personas`, { waitUntil: 'domcontentloaded' })
await shot('12-personas')

await page.goto(`${BASE}/reportes`, { waitUntil: 'domcontentloaded' })
await shot('13-reportes')

await page.goto(`${BASE}/tickets`, { waitUntil: 'domcontentloaded' })
await shot('14-tickets')
const detailBtn = page.locator('button:has-text("Ver detalle")').first()
if (await detailBtn.count()) {
  await detailBtn.click()
  await shot('15-ticket-detalle')
  await page.keyboard.press('Escape')
  await page.waitForTimeout(300)
}

// ---------- Admin de sistema ----------
await page.evaluate(() => { localStorage.clear() })
await page.goto(`${BASE}/login`, { waitUntil: 'domcontentloaded' })
await login('admin.sistema', 'demo123')
await page.goto(`${BASE}/usuarios`, { waitUntil: 'domcontentloaded' })
await shot('16-usuarios')
await page.click('text=Crear usuario')
await shot('17-usuarios-crear')
await page.keyboard.press('Escape')

await browser.close()
console.log('done')
