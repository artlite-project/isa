// The built site, as it is served: npm run preview [port]
import { serve } from './common.mjs'

const site = await serve(Number(process.argv[2] ?? 4321))
console.log(site.url)
