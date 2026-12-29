// The figures as files, for the Markdown; the pages have them inline.
import { existsSync, readFileSync, readdirSync } from 'node:fs'
import { join } from 'node:path'
import type { APIRoute } from 'astro'
import { DOCS } from '../../../lib/docs'

const folder = join(DOCS, 'figures')

export function getStaticPaths() {
  const files = existsSync(folder) ? readdirSync(folder, { recursive: true, encoding: 'utf8' }) : []
  return files.filter((f) => f.endsWith('.svg')).map((f) => ({ params: { name: f.replaceAll('\\', '/').slice(0, -4) } }))
}

export const GET: APIRoute = ({ params }) =>
  new Response(readFileSync(join(folder, `${params.name}.svg`), 'utf8'), { headers: { 'content-type': 'image/svg+xml' } })
