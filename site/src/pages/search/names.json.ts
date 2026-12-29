import type { APIRoute } from 'astro'
import { names } from '../../lib/names'

export const GET: APIRoute = () => new Response(JSON.stringify(names()), { headers: { 'content-type': 'application/json' } })
