// The PDF, printed by Chrome from the single HTML file.
import { existsSync, readFileSync, statSync, writeFileSync } from 'node:fs'
import { join } from 'node:path'
import { pathToFileURL } from 'node:url'
import { PDFDocument } from 'pdf-lib'
import { DIST, browser } from './common.mjs'

const source = join(DIST, 'download/aie2p.html')
const target = join(DIST, 'download/aie2p.pdf')
if (!existsSync(source)) throw new Error('No single HTML file: run "npm run build" first.')

const started = Date.now()
const chrome = await browser()
const page = await chrome.newPage()
await page.emulateMedia({ media: 'print', colorScheme: 'light' })
await page.goto(pathToFileURL(source).href, { waitUntil: 'load', timeout: 0 })
const footer =
  '<div style="width: 100%; font: 8px \'Liberation Sans\', sans-serif; color: #555; padding: 0 14mm; display: flex; justify-content: space-between">' +
  '<span>The AIE2P instruction set</span><span><span class="pageNumber"></span> / <span class="totalPages"></span></span></div>'
await page.pdf({
  path: target,
  format: 'A4',
  margin: { top: '14mm', bottom: '16mm', left: '14mm', right: '14mm' },
  displayHeaderFooter: true,
  headerTemplate: '<span></span>',
  footerTemplate: footer,
  outline: true,
  tagged: true,
})
await chrome.close()
// Chrome writes each of the many objects that make the outline by itself and uncompressed: packed, the file is a third.
const document = await PDFDocument.load(readFileSync(target), { updateMetadata: false })
writeFileSync(target, await document.save({ useObjectStreams: true }))
console.log(`download/aie2p.pdf: ${(statSync(target).size / 1e6).toFixed(1)} MB in ${((Date.now() - started) / 1000).toFixed(0)} s`)
