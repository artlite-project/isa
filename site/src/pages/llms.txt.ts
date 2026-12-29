import type { APIRoute } from 'astro'
import { llmsText } from '../lib/single'

export const GET: APIRoute = () => new Response(llmsText(), { headers: { 'content-type': 'text/plain; charset=utf-8' } })
