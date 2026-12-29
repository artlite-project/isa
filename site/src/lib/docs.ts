// The pages of ../docs/aie2p and their order: nav.yaml, then the instruction pages by group.
import { existsSync, readdirSync, readFileSync } from 'node:fs'
import { join, resolve } from 'node:path'
import { parse } from 'yaml'

/** The repository. All npm scripts run in site/. */
export const REPO = resolve(process.cwd(), '..')
export const DOCS = join(REPO, 'docs/aie2p')
export const DATA = join(REPO, 'data/aie2p')

export const SITE = 'https://artlite-project.github.io'
export const BASE = '/isa/'
export const TITLE = 'The AIE2P instruction set'
export const AUTHOR = 'The Artlite project'
export const LICENCE = 'Text CC BY 4.0, data and code Apache-2.0 WITH LLVM-exception'
export const SUMMARY =
  'Reference for the AIE2P instruction set, the vector cores of AMD Ryzen AI NPUs: the core, its tile, its registers and every instruction.'

export interface Front {
  title: string
  summary: string
  group?: string
  mnemonics?: string[]
  defs?: string[]
  control?: Record<string, string>
  status?: Record<string, string>
  api?: string[]
  see_also?: string[]
}

export interface Page {
  /** The path below docs/aie2p without ".md": "instructions/vadd". */
  id: string
  front: Front
  body: string
  source: string
  url: string
  mdUrl: string
  instruction: boolean
}

export interface Section {
  title: string
  pages: Page[]
}

export interface Docs {
  pages: Map<string, Page>
  /** The parts of nav.yaml with the pages that exist. */
  parts: Section[]
  /** The instruction pages by group. */
  groups: Section[]
  /** Listed in nav.yaml, not written yet. */
  pending: Set<string>
}

export function pageUrl(id: string): string {
  const path = id === 'index' ? '' : id.replace(/\/index$/, '') + '/'
  return `${BASE}aie2p/${path}`
}

const warned = new Set<string>()
export function warn(text: string): void {
  if (!warned.has(text)) console.warn(`warning: ${text}`)
  warned.add(text)
}

function readPage(id: string): Page {
  const source = readFileSync(join(DOCS, `${id}.md`), 'utf8')
  const match = /^---\n([\s\S]*?)\n---\n/.exec(source)
  const front = (match ? parse(match[1]) : {}) as Front
  front.title ??= id
  front.summary ??= ''
  return {
    id,
    front,
    source,
    body: match ? source.slice(match[0].length) : source,
    url: pageUrl(id),
    mdUrl: `${BASE}aie2p/${id}.md`,
    instruction: Boolean(front.mnemonics),
  }
}

/** Keeps the result; in "astro dev" until a page or the data changes (astro.config.mjs counts the changes). */
export function once<T>(make: () => T): () => T {
  let value: T | undefined
  let version: number | undefined
  return () => {
    const now = (globalThis as { sourcesVersion?: number }).sourcesVersion
    if (value === undefined || version !== now) {
      value = make()
      version = now
    }
    return value
  }
}

/** What a page sorts by: its first mnemonic; a page without one (the loops) by its name. */
const first = (page: Page) => page.front.mnemonics?.[0] ?? page.id

export const docs = once((): Docs => {
  const pages = new Map<string, Page>()
  const files = readdirSync(DOCS, { recursive: true, encoding: 'utf8' })
  for (const file of files.filter((f) => f.endsWith('.md')).sort()) {
    const id = file.replaceAll('\\', '/').slice(0, -3)
    pages.set(id, readPage(id))
  }

  const nav = parse(readFileSync(join(DOCS, 'nav.yaml'), 'utf8')) as { title: string; pages: string[] }[]
  const pending = new Set<string>()
  const listed = new Set<string>()
  const parts: Section[] = nav.map((part) => ({
    title: part.title,
    pages: part.pages.flatMap((id) => {
      listed.add(id)
      const page = pages.get(id)
      if (page) return [page]
      pending.add(id)
      warn(`nav.yaml: ${id}.md does not exist yet, skipped`)
      return []
    }),
  }))
  const other = [...pages.values()].filter((p) => !listed.has(p.id) && !p.instruction)
  for (const page of other) warn(`${page.id}.md is not in nav.yaml`)
  if (other.length) parts.push({ title: 'Other pages', pages: other })

  // The order of the groups is that of the headings of instructions/index.md (a generated table).
  const order = [...(pages.get('instructions/index')?.body.matchAll(/^## (.+)$/gm) ?? [])].map((m) => m[1])
  const byGroup = new Map<string, Page[]>()
  for (const page of pages.values()) {
    if (!page.instruction || listed.has(page.id)) continue
    const group = page.front.group ?? 'Other instructions'
    if (!byGroup.has(group)) byGroup.set(group, [])
    byGroup.get(group)!.push(page)
  }
  const rank = (name: string) => (order.indexOf(name) + 1 || order.length + 1)
  const groups = [...byGroup]
    .sort(([a], [b]) => rank(a) - rank(b) || a.localeCompare(b))
    .map(([title, list]) => ({
      title,
      pages: list.sort((a, b) => first(a).localeCompare(first(b)) || a.id.localeCompare(b.id)),
    }))

  return { pages, parts: parts.filter((p) => p.pages.length), groups, pending }
})

export function json<T>(name: string): T {
  const file = join(DATA, `${name}.json`)
  return (existsSync(file) ? JSON.parse(readFileSync(file, 'utf8')) : {}) as T
}

/**
 * The label of an instruction page where space is short: "vlda.pop.*, vldb.pop.*". The 2D and 3D forms of a mnemonic
 * that is there without them are left out, lane sizes become "*", and what is still too long ends in "…".
 */
export function shortMnemonics(mnemonics: string[], limit: number): string {
  const plane = (name: string) => name.replace(/\.[23]d(?=\.|$)/, '')
  const names = mnemonics.filter((m) => plane(m) === m || !mnemonics.includes(plane(m)))
  if (names.join(', ').length <= limit) return names.join(', ')
  const families = new Map<string, string[][]>()
  for (const name of names) {
    const parts = name.split('.')
    if (!families.has(parts[0])) families.set(parts[0], [])
    families.get(parts[0])!.push(parts)
  }
  const labels = [...families.values()].flatMap((members) => {
    if (members.length === 1) return [members[0].join('.')]
    let n = 0
    while (members.every((m) => m.length > n && m[n] === members[0][n])) n++
    const sizes = members.every((m) => m.slice(n).every((part) => /^([us]?\d+|bf16|sz\d)$/.test(part)))
    return n > 1 || sizes ? [`${members[0].slice(0, n).join('.')}.*`] : members.map((m) => m.join('.'))
  })
  let n = labels.length
  const text = () => labels.slice(0, n).join(', ') + (n < labels.length ? ', …' : '')
  while (n > 1 && text().length > limit) n--
  return text()
}
