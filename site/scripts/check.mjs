// Checks the built site: npm run check. Exit code 1 if something is wrong.
//   1. every link and anchor of dist leads somewhere, and nothing is loaded from another host
//   2. no page scrolls sideways at a width of 360 px
//   3. contrast and the other rules of axe-core, in light and dark, on a page of each kind
import { readFileSync } from 'node:fs'
import { createRequire } from 'node:module'
import { join } from 'node:path'
import GithubSlugger from 'github-slugger'
import { BASE, DIST, SITE, browser, fileOf, files, serve } from './common.mjs'

const faults = []
const all = files()
// Pagefind's own files are not ours to check.
const html = all.filter((f) => f.endsWith('.html') && !f.startsWith('pagefind/'))

// --- links ------------------------------------------------------------------------------------------------------------

const unescape = (text) => text.replace(/&quot;/g, '"').replace(/&#39;|&#x27;/g, "'").replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&#38;|&amp;/g, '&')
const read = (file) => readFileSync(join(DIST, file), 'utf8')
const markup = (text) => text.replace(/<!--[\s\S]*?-->/g, '').replace(/(<(script|style)\b[^>]*>)[\s\S]*?<\/\2>/g, '$1</$2>')

const ids = new Map()
function idsOf(file) {
  let set = ids.get(file)
  if (!set) {
    const found = [...markup(readFileSync(file, 'utf8')).matchAll(/<[^>]*?\sid="([^"]*)"/g)].map((m) => unescape(m[1]))
    ids.set(file, (set = new Set(found)))
    const twice = found.filter((id, i) => found.indexOf(id) !== i)
    if (twice.length) faults.push(`${file.slice(DIST.length + 1)}: ids used twice: ${[...new Set(twice)].slice(0, 5).join(', ')}`)
  }
  return set
}

/** A link from the page at "from" (a path of the site). */
function follow(from, link, where) {
  const url = new URL(link, SITE + from)
  if (url.protocol === 'data:' || url.protocol === 'mailto:') return
  if (url.origin !== SITE || !url.pathname.startsWith(BASE)) {
    if (url.origin === SITE) faults.push(`${where}: link outside the site: ${link}`)
    return
  }
  const file = fileOf(url.pathname)
  if (!file) return faults.push(`${where}: dead link: ${link}`)
  const anchor = decodeURIComponent(url.hash.slice(1))
  if (anchor && file.endsWith('.html') && !idsOf(file).has(anchor)) faults.push(`${where}: no such anchor: ${link}`)
}

const pathOf = (file) => BASE + file.replace(/(^|\/)index\.html$/, '$1')

let links = 0
for (const file of html) {
  const text = markup(read(file))
  idsOf(join(DIST, file))
  // The single file is read from a disk, and so are its links: inside it, or to the site in full.
  const single = file.startsWith('download/')
  for (const [, tag, rest] of text.matchAll(/<([a-zA-Z][\w-]*)((?:\s+[^\s=>]+(?:="[^"]*")?)*)\s*\/?>/g)) {
    for (const [, name, value] of rest.matchAll(/\s(href|src)="([^"]*)"/g)) {
      const link = unescape(value)
      const loads = name === 'src' || (tag === 'link' && !/rel="(canonical|alternate)"/.test(rest))
      if (loads && /^(https?:)?\/\//i.test(link)) faults.push(`${file}: loads from another host: ${link}`)
      if (tag === 'link' && rest.includes('rel="canonical"')) continue
      if (single && !/^(#|https?:|data:)/.test(link)) faults.push(`${file}: a link that needs the site: ${link}`)
      links++
      follow(pathOf(file), link, file)
    }
  }
}
for (const file of all.filter((f) => f.endsWith('.css'))) {
  if (/url\(\s*["']?(https?:)?\/\/|@import/.test(read(file))) faults.push(`${file}: loads from another host`)
}
for (const [, link] of read('llms.txt').matchAll(/\]\(([^)\s]+)\)|(?<=: )https:\S+/g)) {
  if (link) follow(BASE, link, 'llms.txt')
}

// The one Markdown file: its anchors are those that GitHub gives its headings.
{
  const text = read('download/aie2p.md').replace(/^```[\s\S]*?^```/gm, '').replace(/^<!--[\s\S]*?-->/gm, '')
  const slugger = new GithubSlugger()
  const anchors = new Set()
  for (const [, heading] of text.matchAll(/^#{1,6} (.+)$/gm)) {
    anchors.add(slugger.slug(heading.replace(/\[([^\]]*)\]\([^)]*\)/g, '$1').replace(/`/g, '')))
  }
  for (const [, link] of text.replace(/`[^`\n]*`/g, '_').matchAll(/\]\(([^)\s]+)\)/g)) {
    if (link.startsWith('#')) {
      if (!anchors.has(decodeURIComponent(link.slice(1)))) faults.push(`download/aie2p.md: no such anchor: ${link}`)
    } else if (link.startsWith(SITE)) follow(BASE, link, 'download/aie2p.md')
    else if (!/^https?:/.test(link)) faults.push(`download/aie2p.md: a link that needs the site: ${link}`)
  }
}

// The page "Downloads" has the size of each file (scripts/sizes.mjs writes them).
if (/data-size="[^"]*"[^>]*>-</.test(read('aie2p/downloads/index.html'))) faults.push('aie2p/downloads/: a size is missing')

// The names of the search.
const names = JSON.parse(read('search/names.json'))
for (const [name, , url, anchor] of names.names) follow(BASE, names.urls[url] + (anchor ? `#${anchor}` : ''), `search: ${name}`)
console.log(`links: ${links} in ${html.length} pages, ${names.names.length} names of the search`)

// --- width ------------------------------------------------------------------------------------------------------------

const site = await serve()
const chrome = await browser()
// The redirect at /isa/ leaves at once, and the single file has its own check below.
const pages = html.filter((f) => f !== 'index.html' && !f.startsWith('download/')).map(pathOf)
{
  const queue = [...pages, `${BASE}download/aie2p.html`]
  const context = await chrome.newContext({ viewport: { width: 360, height: 800 } })
  const one = async () => {
    const page = await context.newPage()
    for (let path; (path = queue.shift()); ) {
      await page.goto(site.origin + path, { waitUntil: 'load', timeout: 60000 })
      // Two frames: the scripts have made their boxes and measured the tables.
      await page.evaluate(() => new Promise((done) => requestAnimationFrame(() => requestAnimationFrame(done))))
      const [wide, width] = await page.evaluate(() => [document.documentElement.scrollWidth, document.documentElement.clientWidth])
      if (wide > width) faults.push(`${path}: scrolls sideways at 360 px (${wide} px wide)`)
    }
    await page.close()
  }
  await Promise.all([one(), one(), one(), one()])
  await context.close()
  console.log(`width: ${pages.length + 1} pages at 360 px`)
}

// --- contrast and the rest of axe -------------------------------------------------------------------------------------

{
  const axe = readFileSync(createRequire(import.meta.url).resolve('axe-core/axe.min.js'), 'utf8')
  const first = (pattern) => pages.find((p) => pattern.test(p))
  const sample = [
    `${BASE}aie2p/`,
    first(/notation\/$/),
    first(/instructions\/vadd\/$/),
    first(/instructions\/vlda-ups\/$/),
    first(/tile\/events-core\/$/),
    first(/downloads\/$/),
  ].filter(Boolean)
  let checked = 0
  for (const colorScheme of ['light', 'dark']) {
    for (const width of [1440, 360]) {
      const context = await chrome.newContext({ viewport: { width, height: 800 }, colorScheme })
      const page = await context.newPage()
      const run = async (label) => {
        await page.evaluate(axe)
        const found = await page.evaluate(async () => (await window.axe.run(document, { resultTypes: ['violations'] })).violations)
        for (const v of found) {
          faults.push(`${label} (${colorScheme}, ${width} px): ${v.id}: ${v.help}: ${v.nodes.slice(0, 3).map((n) => n.target.join(' ')).join(', ')}`)
        }
        checked++
      }
      for (const path of sample) {
        await page.goto(site.origin + path, { waitUntil: 'load' })
        await run(path)
      }
      await page.goto(site.origin + sample[0], { waitUntil: 'load' })
      await page.keyboard.press('/')
      await page.keyboard.type('vadd')
      await page.waitForSelector('[role="option"] .excerpt')
      await run('the open search')
      await context.close()
    }
  }
  console.log(`axe: ${checked} pages in light and dark`)
}

await chrome.close()
site.close()

if (!all.includes('download/aie2p.pdf')) console.log('note: no PDF in this copy ("npm run pdf")')
for (const fault of faults.slice(0, 60)) console.log(`  ${fault}`)
console.log(faults.length ? `${faults.length} faults` : 'no faults')
process.exit(faults.length ? 1 : 0)
