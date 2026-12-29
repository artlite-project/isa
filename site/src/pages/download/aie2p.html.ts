import type { APIRoute } from 'astro'
import { singleHtml } from '../../lib/single'

export const GET: APIRoute = () => new Response(singleHtml(), { headers: { 'content-type': 'text/html; charset=utf-8' } })
