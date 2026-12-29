import { defineConfig } from 'astro/config'
import { fileURLToPath } from 'node:url'

// The pages come from ../docs and ../data: when they change, forget what was made of them and reload the browser.
const sources = ['../docs', '../data'].map((dir) => fileURLToPath(new URL(dir, import.meta.url)))
const watchSources = {
  name: 'watch-sources',
  configureServer(server) {
    server.watcher.add(sources)
    server.watcher.on('all', (_event, path) => {
      if (!sources.some((dir) => path.startsWith(dir))) return
      globalThis.sourcesVersion = (globalThis.sourcesVersion ?? 0) + 1
      server.hot.send({ type: 'full-reload' })
    })
  },
}

export default defineConfig({
  site: 'https://artlite-project.github.io',
  base: '/isa',
  trailingSlash: 'always',
  devToolbar: { enabled: false },
  vite: { plugins: [watchSources] },
})
