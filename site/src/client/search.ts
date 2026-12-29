// Search: names first (instructions, registers, events, builtins: an index made at build time), then Pagefind's
// results in the text. Both are loaded when the search is used.
import type { Names } from '../lib/names'

interface PagefindResult {
  url: string
  excerpt: string
  meta: { title: string }
  content: string
  sub_results: { title: string; url: string; excerpt: string }[]
}
interface Pagefind {
  debouncedSearch(query: string, options?: object, ms?: number): Promise<{ results: { data(): Promise<PagefindResult> }[] } | null>
}

/** So many names at most, so that the results in the text are in sight. */
const SHOWN = 12

const base = document.body.dataset.base!
const dialog = document.querySelector<HTMLDialogElement>('dialog.search')!
const input = dialog.querySelector('input')!
const box = dialog.querySelector<HTMLElement>('#search-results')!
const status = dialog.querySelector<HTMLElement>('.search-status')!

let names: Promise<Names> | undefined
let pagefind: Promise<Pagefind | null> | undefined
let options: HTMLAnchorElement[] = []
let selected = -1
let run = 0

function load(): void {
  names ??= fetch(`${base}search/names.json`).then((r) => r.json())
  pagefind ??= import(/* @vite-ignore */ `${base}pagefind/pagefind.js`).then(
    (module) => module as Pagefind,
    () => null,
  )
}

/** How well a name matches, smaller is better; null: not at all. */
function score(query: string, name: string, kind: string): number | null {
  if (name === query) return 0
  if (/^0x[0-9a-f]+$/.test(query)) {
    if (!name.startsWith('0x')) return null
    // An address is the same with or without leading zeros.
    if (parseInt(name, 16) === parseInt(query, 16)) return 0
    return name.startsWith(query) ? 2 : null
  }
  // The next part of a name, or a title ("Locks"), before a longer word.
  if (name.startsWith(query)) return kind === 'page' || /[._]/.test(name[query.length]) ? 1 : 2
  // A word of a page's title, then a part of a name.
  if (name.includes(` ${query}`)) return 3
  if (name.includes(`_${query}`) || name.includes(`.${query}`)) return 4
  // "core status": every word of the query, anywhere.
  return query.length >= 3 && query.split(/\s+/).every((word) => name.includes(word)) ? 5 : null
}

function findNames(index: Names, query: string): number[] {
  const found: [number, number][] = []
  index.names.forEach(([name, kind], i) => {
    const s = score(query, name.toLowerCase(), index.kinds[kind])
    if (s !== null) found.push([s, i])
  })
  found.sort(([s, i], [t, j]) => {
    const [a, k] = index.names[i]
    const [b, l] = index.names[j]
    // Equally good: where the query begins the name, instructions first; then the shorter name. The same name keeps the
    // order of the index.
    return s - t || (s < 3 && k - l) || a.length - b.length || k - l || a.localeCompare(b) || i - j
  })
  return found.map(([, i]) => i)
}

const plural = (n: number, word: string) => `${n} ${word}${n === 1 ? '' : 's'}`

function element(tag: string, className: string, text?: string): HTMLElement {
  const e = document.createElement(tag)
  e.className = className
  if (text !== undefined) e.textContent = text
  return e
}

/**
 * Pagefind offers pages with a shorter beginning of a word where it has none with the word. A page is kept only if it
 * has every word of the query, give or take its ending.
 */
function holds(content: string, query: string): boolean {
  const text = content.toLowerCase()
  const words = query.match(/[a-z0-9]+/g) ?? []
  return words.every((w) => text.includes(w.length > 4 ? w.slice(0, Math.max(4, w.length - 3)) : w))
}

function option(url: string): HTMLAnchorElement {
  const a = document.createElement('a')
  a.href = url
  a.id = `search-option-${options.length}`
  a.setAttribute('role', 'option')
  a.setAttribute('aria-selected', 'false')
  a.tabIndex = -1
  options.push(a)
  return a
}

function group(title: string): HTMLElement {
  const g = element('div', '')
  g.setAttribute('role', 'group')
  g.setAttribute('aria-label', title)
  const heading = element('div', 'group-title', title)
  heading.setAttribute('aria-hidden', 'true')
  g.append(heading)
  box.append(g)
  return g
}

function select(i: number, scroll = true): void {
  options[selected]?.setAttribute('aria-selected', 'false')
  selected = options.length ? (i + options.length) % options.length : -1
  const now = options[selected]
  if (!now) return input.removeAttribute('aria-activedescendant')
  now.setAttribute('aria-selected', 'true')
  input.setAttribute('aria-activedescendant', now.id)
  if (scroll) now.scrollIntoView({ block: 'nearest' })
}

async function update(): Promise<void> {
  const query = input.value.trim().toLowerCase()
  const mine = ++run
  if (!query) {
    box.replaceChildren()
    options = []
    select(-1)
    input.setAttribute('aria-expanded', 'false')
    status.textContent = 'Arrows move, Enter opens, Escape closes.'
    return
  }
  const index = await names!
  if (mine !== run) return
  box.replaceChildren()
  options = []
  selected = -1
  box.scrollTop = 0
  const found = findNames(index, query)
  const counted = (found.length > SHOWN ? `${SHOWN} of ` : '') + plural(found.length, 'name')
  if (found.length) {
    const list = group('Names')
    for (const i of found.slice(0, SHOWN)) {
      const [name, kind, url, anchor, note] = index.names[i]
      const a = option(index.urls[url] + (anchor ? `#${anchor}` : ''))
      const head = element('span', 'head')
      head.append(element('span', 'found', name), element('span', 'note', note), element('span', 'kind', index.kinds[kind]))
      a.append(head)
      list.append(a)
    }
  }
  input.setAttribute('aria-expanded', 'true')
  select(0, false)
  status.textContent = `${counted}; searching the text.`

  const engine = await pagefind!
  if (mine !== run) return
  if (!engine) {
    status.textContent = `${counted}. The search in the text needs a built copy of the site.`
    return
  }
  const search = await engine.debouncedSearch(input.value.trim(), {}, 150)
  if (!search || mine !== run) return
  const offered = await Promise.all(search.results.slice(0, 16).map((r) => r.data()))
  if (mine !== run) return
  const pages = offered.filter((page) => holds(page.content, query)).slice(0, 8)
  if (pages.length) {
    const list = group('Text')
    for (const page of pages) {
      // The section with the most matches, where the match is below a heading.
      const sections = page.sub_results.filter((s) => s.url.includes('#'))
      const section = sections.find((s) => s.excerpt === page.excerpt) ?? sections[0]
      const a = option(section?.url ?? page.url)
      const head = element('span', 'head')
      head.append(element('span', 'title', page.meta.title))
      if (section && section.title !== page.meta.title) head.append(element('span', 'note', section.title.replace(/ #$/, '')))
      const excerpt = element('div', 'excerpt')
      // Pagefind escapes the text of an excerpt; only its <mark> is markup.
      excerpt.innerHTML = section?.excerpt ?? page.excerpt
      a.append(head, excerpt)
      list.append(a)
    }
  }
  if (selected < 0) select(0, false)
  status.textContent = options.length ? `${counted}, ${plural(pages.length, 'page')} of text.` : 'Nothing found.'
}

function open(): void {
  if (dialog.open) return
  load()
  dialog.showModal()
  input.select()
  void update()
}

document.querySelector('.search-open')!.addEventListener('click', open)
dialog.querySelector('.search-close')!.addEventListener('click', () => dialog.close())
document.addEventListener('keydown', (event) => {
  const typing = (event.target as Element).closest('input, textarea, select, [contenteditable]')
  if (event.key === '/' && !typing && !event.ctrlKey && !event.metaKey && !event.altKey) {
    event.preventDefault()
    open()
  }
})
input.addEventListener('input', () => void update())
input.addEventListener('keydown', (event) => {
  if (event.key === 'ArrowDown' || event.key === 'ArrowUp') {
    event.preventDefault()
    select(selected + (event.key === 'ArrowDown' ? 1 : -1))
  } else if (event.key === 'Enter') {
    event.preventDefault()
    options[selected]?.click()
  }
})
dialog.addEventListener('click', (event) => {
  // A click beside the box closes it.
  if (event.target === dialog) return dialog.close()
  const link = (event.target as Element).closest('a')
  if (!link || event.ctrlKey || event.metaKey || event.shiftKey) return
  dialog.close()
  // To the place where one is already: the browser would not scroll again.
  if (link.href === location.href && location.hash) document.getElementById(location.hash.slice(1))?.scrollIntoView()
})
