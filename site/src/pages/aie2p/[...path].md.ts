// Each page's Markdown, next to it.
import type { APIRoute } from 'astro'
import { docs } from '../../lib/docs'

export function getStaticPaths() {
  return [...docs().pages.keys()].map((id) => ({ params: { path: id } }))
}

export const GET: APIRoute = ({ params }) =>
  new Response(docs().pages.get(params.path!)!.source, { headers: { 'content-type': 'text/markdown; charset=utf-8' } })
