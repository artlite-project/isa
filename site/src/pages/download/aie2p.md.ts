import type { APIRoute } from 'astro'
import { singleMarkdown } from '../../lib/single'

export const GET: APIRoute = () => new Response(singleMarkdown(), { headers: { 'content-type': 'text/markdown; charset=utf-8' } })
