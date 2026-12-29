// The index of names for the search: each name with the page, and the row, where a reader finds it.
import { docs, json, once, type Page } from './docs'
import { rowsOf } from './pages'

/** The order among equally good matches. The search shows the label. */
export const KINDS = ['instruction', 'page', 'register', 'tile register', 'event', 'definition', 'builtin', 'API'] as const
type Kind = (typeof KINDS)[number]

export interface Names {
  kinds: readonly string[]
  urls: string[]
  /** name, kind, url, anchor, note */
  names: [string, number, number, string, string][]
}

interface TileRegister {
  module: string
  name: string
  offset: string
}

const MODULES: [string, string, string][] = [
  ['CORE_MODULE', 'core', 'core module'],
  ['MEMORY_MODULE', 'memory', 'memory module'],
  ['MEM_TILE_MODULE', 'memtile', 'memory tile'],
  ['PL_MODULE', 'shim', 'shim tile'],
  ['NOC_MODULE', 'noc', 'shim tile, NoC module'],
]

export const names = once((): Names => {
  const { pages } = docs()
  const urls: string[] = []
  const urlIndex = new Map<string, number>()
  const list: Names['names'] = []
  const seen = new Set<string>()

  const add = (name: string, kind: Kind, page: Page, anchor = '', note = '') => {
    const key = `${name}\0${kind}\0${page.id}\0${anchor}`
    if (seen.has(key)) return
    seen.add(key)
    let url = urlIndex.get(page.url)
    if (url === undefined) urlIndex.set(page.url, (url = urls.push(page.url) - 1))
    list.push([name, KINDS.indexOf(kind), url, anchor, note])
  }

  // Several pages can have the same name. The first is the page that is called so (vadd), then those with this very
  // mnemonic, then those with a longer one (vadd.f); among them the page with the shorter name.
  const instructionPages = [...pages.values()].filter((p) => p.instruction).sort((a, b) => a.id.length - b.id.length)
  const definitions = json<Record<string, { page: string; mnemonic: string }>>('instructions')

  const stems = (page: Page) => page.front.mnemonics!.map((m) => m.split('.')[0])
  const addInstructions = (of: (page: Page) => string[]) => {
    for (const page of instructionPages) for (const name of of(page)) add(name, 'instruction', page, '', page.front.title)
  }
  addInstructions((page) => stems(page).filter((stem) => page.id === `instructions/${stem}`))
  addInstructions((page) => page.front.mnemonics!)
  addInstructions(stems)
  for (const page of instructionPages) {
    for (const api of page.front.api ?? []) if (!api.startsWith('__builtin')) add(api, 'API', page, '', page.front.title)
  }
  for (const page of pages.values()) if (!page.instruction) add(page.front.title, 'page', page)

  // Registers of the core: the row of the page of registers.
  const registerPage = pages.get('registers')
  if (registerPage) {
    const rows = rowsOf(registerPage)
    for (const [key, register] of Object.entries(json<Record<string, { asm?: string; bits?: number }>>('registers'))) {
      // The assembler's name, except for those that the pages write in another way: crSat, srsSign0, l0 (r1:r0).
      const name = /^(cr|sr)[A-Z]|Sign|^l\d/.test(key) ? key : (register.asm ?? key)
      const bits = register.bits ? `${register.bits} bit${register.bits > 1 ? 's' : ''}, core` : 'core'
      // (wl0 is in the row that has `wl`)
      add(name, 'register', registerPage, rows.get(name) ?? rows.get(name.replace(/\d+$/, '')) ?? '', bits)
    }
  }

  // Registers of the tile, by name and by address.
  const tileRegisters = json<TileRegister[]>('tile_registers')
  for (const [module, stem, label] of MODULES) {
    const page = pages.get(`tile/registers-${stem}`)
    if (!page) continue
    const rows = rowsOf(page)
    for (const register of Array.isArray(tileRegisters) ? tileRegisters : []) {
      if (register.module !== module) continue
      const address = `0x${parseInt(register.offset, 16).toString(16).toUpperCase().padStart(5, '0')}`
      const anchor = rows.get(register.name) ?? ''
      add(register.name, 'tile register', page, anchor, `${address}, ${label}`)
      add(address, 'tile register', page, anchor, `${register.name}, ${label}`)
    }
  }

  const events = json<Record<string, Record<string, string>>>('tile_events')
  for (const [, stem, label] of MODULES) {
    const page = pages.get(`tile/events-${stem}`)
    if (!page) continue
    const rows = rowsOf(page)
    for (const [number, name] of Object.entries(events[stem] ?? {})) add(name, 'event', page, rows.get(name) ?? '', `event ${number}, ${label}`)
  }

  for (const page of instructionPages) {
    const rows = rowsOf(page)
    for (const [name, definition] of Object.entries(definitions)) {
      if (definition.page === page.id.slice('instructions/'.length)) add(name, 'definition', page, rows.get(name) ?? '', definition.mnemonic)
    }
  }

  const builtins = json<Record<string, { instructions?: string[] }>>('builtins')
  const builtinPage = pages.get('builtins')
  const builtinRows = builtinPage && rowsOf(builtinPage)
  for (const [name, builtin] of Object.entries(builtins)) {
    if (builtinPage) add(name, 'builtin', builtinPage, builtinRows!.get(name) ?? '', 'types and instructions')
    for (const id of builtin.instructions ?? []) {
      const page = pages.get(`instructions/${definitions[id]?.page}`)
      if (page) add(name, 'builtin', page, '', `instruction page: ${page.front.title}`)
    }
  }

  return { kinds: KINDS, urls, names: list }
})
