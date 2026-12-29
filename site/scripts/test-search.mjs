// The search in a real browser: npm run test:search (after "npm run build").
import { browser, serve } from './common.mjs'

/** What is typed, and what the first result has to be: the page, and the text of the row that it points at. */
const CASES = [
  { query: 'vlda.ups.2x', page: /instructions\/vlda-ups\/$/ },
  { query: 'srFifo_uf', page: /(\/registers|instructions\/(vld-pop|vldb-fillx|vld-fill))\/(#|$)/, row: 'srFifo_uf' },
  { query: '0x340D0', page: /tile\/registers-core\/#/, row: 'TRACE_CONTROL0' },
  { query: 'AXI_MM_SLAVE_ERROR', page: /tile\/events-core\/#/, row: 'AXI_MM_SLAVE_ERROR' },
  { query: '__builtin_aie2p_vbcst_shuffle16', page: /(\/builtins\/#|instructions\/vbcstshfl\/)/, row: '__builtin_aie2p_vbcst_shuffle16' },
  // Of several pages with a name, the one that is called so, then the plain mnemonic.
  { query: 'vadd', page: /instructions\/vadd\/$/ },
  { query: 'lda', page: /instructions\/lda-scalar\/$/ },
  { query: 'lock', page: /core\/locks\/$/ },
  { query: 'wl3', page: /\/registers\/#/, row: 'wl' },
  { query: 'trace control', page: /tile\/registers-core\/#/, row: 'TRACE_CONTROL0' },
]

const failures = []
const expect = (truth, text) => truth || failures.push(text)

const site = await serve()
const chrome = await browser()
const page = await (await chrome.newContext({ viewport: { width: 1280, height: 800 } })).newPage()
page.on('pageerror', (error) => failures.push(`script error: ${error.message}`))
const first = page.locator('[role="option"]').first()
const selected = page.locator('[role="option"][aria-selected="true"]')
const open = () => page.evaluate(() => document.querySelector('dialog.search').open)

for (const { query, page: wanted, row } of CASES) {
  await page.goto(`${site.url}aie2p/notation/`, { waitUntil: 'load' })
  const started = Date.now()
  await page.keyboard.press('/')
  await page.keyboard.type(query)
  await first.waitFor()
  const took = Date.now() - started
  const href = await first.getAttribute('href')
  console.log(`${query}  ->  ${href}  (${took} ms)`)
  expect(wanted.test(href), `${query}: the first result is ${href}`)
  await page.keyboard.press('Enter')
  await page.waitForURL(`**${href}`)
  expect(!(await open()), `${query}: the search stays open after Enter`)
  if (row && href.includes('#')) {
    const target = page.locator(':target')
    await target.waitFor()
    // The id is on a row, or for some tables on a cell.
    const found = await target.evaluate((e) => ({
      text: e.closest('tr').textContent,
      marked: getComputedStyle(e.querySelector('td') ?? e).backgroundColor !== 'rgba(0, 0, 0, 0)',
      top: e.getBoundingClientRect().top,
    }))
    expect(found.text.includes(row), `${query}: the row linked to is "${found.text.slice(0, 80)}"`)
    expect(found.marked, `${query}: the row linked to is not marked`)
    // Below the bar at the top, and in the window.
    await page.waitForTimeout(100)
    const top = await target.evaluate((e) => e.getBoundingClientRect().top)
    expect(top >= 48 && top < 800, `${query}: the row linked to is at ${Math.round(top)} px`)
  }
}

// The keyboard: arrows move, Escape closes, and results of the text follow the names.
await page.goto(`${site.url}aie2p/`, { waitUntil: 'load' })
await page.keyboard.press('/')
expect(await open(), '"/" does not open the search')
await page.keyboard.type('saturate')
await page.locator('[role="option"] .excerpt').first().waitFor()
const count = await page.locator('[role="option"]').count()
expect(count > 3, `"saturate": ${count} results`)
const at = () => selected.getAttribute('id')
const start = await at()
await page.keyboard.press('ArrowDown')
expect((await at()) !== start, 'the down arrow does not move')
await page.keyboard.press('ArrowUp')
expect((await at()) === start, 'the up arrow does not move back')
await page.keyboard.press('ArrowUp')
expect((await at()) === `search-option-${count - 1}`, 'the up arrow does not go round to the last result')
await page.keyboard.press('Escape')
expect(!(await open()), 'Escape does not close the search')

// Words that are no name: the text search alone.
await page.keyboard.press('/')
await page.locator('dialog input').fill('wraps at the lane width')
await page.locator('[role="option"] .excerpt').first().waitFor()
const text = await first.getAttribute('href')
console.log(`"wraps at the lane width"  ->  ${text}`)
expect(text.startsWith('/isa/aie2p/'), `text search: ${text}`)
await page.locator('dialog input').fill('qqqzzzxx')
await page.waitForFunction(() => document.querySelector('.search-status').textContent === 'Nothing found.')

await chrome.close()
site.close()
for (const failure of failures) console.log(`  ${failure}`)
console.log(failures.length ? `${failures.length} failures` : 'the search passes')
process.exit(failures.length ? 1 : 0)
