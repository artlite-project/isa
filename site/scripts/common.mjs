// What the scripts share: the built site, a server for it, and Chrome.
import { createReadStream, existsSync, readdirSync, statSync } from 'node:fs'
import { createServer } from 'node:http'
import { delimiter, extname, join, normalize } from 'node:path'
import { fileURLToPath } from 'node:url'
import { chromium } from 'playwright-core'
import { BASE } from '../src/lib/docs.ts'

export { BASE, SITE } from '../src/lib/docs.ts'
export const DIST = fileURLToPath(new URL('../dist', import.meta.url))

const TYPES = {
  '.css': 'text/css',
  '.html': 'text/html; charset=utf-8',
  '.js': 'text/javascript',
  '.json': 'application/json',
  '.md': 'text/markdown; charset=utf-8',
  '.pdf': 'application/pdf',
  '.svg': 'image/svg+xml',
  '.txt': 'text/plain; charset=utf-8',
  '.wasm': 'application/wasm',
}

/** The file of dist that a path of the site serves, or null. */
export function fileOf(path) {
  if (!path.startsWith(BASE)) return null
  let file = join(DIST, normalize(decodeURIComponent(path.slice(BASE.length - 1))))
  if (path.endsWith('/')) file = join(file, 'index.html')
  return existsSync(file) && statSync(file).isFile() ? file : null
}

/** Serves dist below /isa/, as the site is served. */
export async function serve(port = 0) {
  if (!existsSync(DIST)) throw new Error('No dist: run "npm run build" first.')
  const server = createServer((request, response) => {
    const path = new URL(request.url, 'http://localhost').pathname
    const file = fileOf(path)
    const found = file ?? join(DIST, '404.html')
    response.writeHead(file ? 200 : 404, { 'content-type': TYPES[extname(found)] ?? 'application/octet-stream' })
    createReadStream(found).pipe(response)
  })
  await new Promise((done) => server.listen(port, '127.0.0.1', done))
  const origin = `http://127.0.0.1:${server.address().port}`
  return { origin, url: origin + BASE, close: () => server.close() }
}

/** All files below dist, as paths relative to it. */
export function files() {
  return readdirSync(DIST, { recursive: true, encoding: 'utf8' })
    .map((f) => f.replaceAll('\\', '/'))
    .filter((f) => statSync(join(DIST, f)).isFile())
    .sort()
}

/** Chrome or Chromium: $CHROME_PATH, else the usual places. */
export function chromePath() {
  if (process.env.CHROME_PATH) return process.env.CHROME_PATH
  const names = ['google-chrome-stable', 'google-chrome', 'chromium', 'chromium-browser', 'chrome']
  const candidates = [
    ...(process.env.PATH ?? '').split(delimiter).flatMap((dir) => names.map((name) => join(dir, name))),
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
  ]
  const found = candidates.find((path) => existsSync(path))
  if (!found) throw new Error('No Chrome found: set CHROME_PATH to its executable.')
  return found
}

export const browser = () => chromium.launch({ executablePath: chromePath(), headless: true })
