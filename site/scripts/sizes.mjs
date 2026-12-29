// Writes the sizes of the files into the page "Downloads". A file that is not there (the PDF before "npm run pdf") is
// named without a link.
import { existsSync, readFileSync, statSync, writeFileSync } from 'node:fs'
import { join } from 'node:path'
import { BASE, DIST } from './common.mjs'

const size = (bytes) => (bytes < 1e6 ? `${Math.max(1, Math.round(bytes / 1e3))} KB` : `${(bytes / 1e6).toFixed(1)} MB`)

const page = join(DIST, 'aie2p/downloads/index.html')
let html = readFileSync(page, 'utf8')
html = html.replace(/(<td\b[^>]*\sdata-size="([^"]+)"[^>]*>)[^<]*(<\/td>)/g, (_all, start, file, end) => {
  const path = join(DIST, file)
  return start + (existsSync(path) ? size(statSync(path).size) : 'not in this copy') + end
})
html = html.replace(/<tr data-file="([^"]+)"([\s\S]*?)<\/tr>/g, (row, file) => {
  const href = `href="${BASE}${file}"`
  const missing = `data-missing="${BASE}${file}"`
  return existsSync(join(DIST, file)) ? row.replace(missing, href) : row.replace(href, missing)
})
writeFileSync(page, html)
