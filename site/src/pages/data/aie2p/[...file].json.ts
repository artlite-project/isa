// The data files, as they are.
import { readFileSync, readdirSync } from 'node:fs'
import { join } from 'node:path'
import type { APIRoute } from 'astro'
import { DATA } from '../../../lib/docs'

export function getStaticPaths() {
  const files = readdirSync(DATA, { recursive: true, encoding: 'utf8' }).filter((f) => f.endsWith('.json'))
  // (the ".json" is in the name of this route, so that "astro dev" takes it for a file)
  return files.map((f) => ({ params: { file: f.replaceAll('\\', '/').slice(0, -5) } }))
}

export const GET: APIRoute = ({ params }) =>
  new Response(readFileSync(join(DATA, `${params.file}.json`)), { headers: { 'content-type': 'application/json' } })
