// Markdown to HTML, for a page of the site and for the single HTML file.
import { existsSync, readFileSync } from 'node:fs'
import { join, posix } from 'node:path'
import GithubSlugger from 'github-slugger'
import { Marked, type Tokens } from 'marked'
import { BASE, DOCS, SITE, docs, pageUrl, warn, type Page } from './docs'
import { figure } from './figure'

/** A table with more rows gets a filter box and sorting. */
const BIG = 25

export interface Heading {
  depth: number
  id: string
  html: string
}

/** A row of a table: the names in code spans that it holds, those of its first cell again by themselves, its anchor. */
export interface Row {
  names: string[]
  first: string[]
  id: string
}

export interface Rendered {
  html: string
  headings: Heading[]
  rows: Row[]
}

export const escape = (text: string): string =>
  text.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;')

const unescape = (text: string): string =>
  text.replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&#39;/g, "'").replace(/&amp;/g, '&')

/** The text of rendered inline HTML. */
export const plain = (html: string): string => unescape(html.replace(/<[^>]*>/g, ''))

/** The id of a page inside the single files. */
export const fileId = (id: string): string => id.replaceAll('/', '-')

export type Target =
  | { kind: 'external'; url: string }
  | { kind: 'page'; id: string; anchor: string }
  | { kind: 'file'; url: string }
  | { kind: 'pending' }

/** Where a link of a Markdown page leads. */
export function resolveLink(page: Page, href: string): Target {
  if (/^[a-z][a-z0-9+.-]*:/i.test(href)) return { kind: 'external', url: href }
  const [path, anchor = ''] = href.split('#')
  if (!path) return { kind: 'page', id: page.id, anchor }
  const target = posix.join(posix.dirname(page.id), path)
  const { pages, pending } = docs()
  if (target.endsWith('.md')) {
    const id = target.slice(0, -3)
    if (pages.has(id)) return { kind: 'page', id, anchor }
    if (pending.has(id)) {
      warn(`${id}.md is linked but does not exist yet: the links are shown as text`)
      return { kind: 'pending' }
    }
  } else if (target.startsWith('figures/')) {
    return { kind: 'file', url: `${BASE}aie2p/${target}` }
  }
  const repo = posix.join('docs/aie2p', posix.dirname(page.id), path)
  if (repo.startsWith('data/')) return { kind: 'file', url: BASE + repo }
  // A dead link: it stays, and "npm run check" reports it.
  warn(`${page.id}.md: dead link ${href}`)
  return { kind: 'file', url: target.endsWith('.md') ? pageUrl(target.slice(0, -3)) : `${BASE}aie2p/${target}` }
}

interface Options {
  /** The single HTML file: anchors get the page's id, links stay inside the file. */
  single?: boolean
  /** The styles of figures that the document holds already: each is written once. */
  styles?: Set<string>
}

export function render(page: Page, markdown: string, { single = false, styles = new Set() }: Options = {}): Rendered {
  const slugger = new GithubSlugger()
  const prefix = single ? `${fileId(page.id)}--` : ''
  const headings: Heading[] = []
  const rows: Row[] = []
  const rowIds = new Map<string, number>()
  let figures = 0

  const linkUrl = (href: string): string | null => {
    const target = resolveLink(page, href)
    switch (target.kind) {
      case 'external':
        return target.url
      case 'pending':
        return null
      case 'file':
        return single ? SITE + target.url : target.url
      case 'page': {
        const hash = target.anchor ? `#${target.anchor}` : ''
        if (single) return `#${fileId(target.id)}${target.anchor ? `--${target.anchor}` : ''}`
        return target.id === page.id && hash ? hash : pageUrl(target.id) + hash
      }
    }
  }

  const rowId = (key: string): string => {
    const base = `r-${key.replace(/[^\w.-]+/g, '_')}`
    const n = rowIds.get(base) ?? 0
    rowIds.set(base, n + 1)
    return prefix + (n ? `${base}-${n}` : base)
  }

  const marked = new Marked({ gfm: true })
  marked.use({
    renderer: {
      html({ text }) {
        return text.replace(/<!--[\s\S]*?-->/g, '')
      },
      codespan({ text }) {
        // In a table, only a long one may break: at its spaces, or a name after a "_" where the page is narrow.
        if (text.length <= 30) return `<code>${escape(text)}</code>`
        if (text.includes(' ')) return `<code class="long">${escape(text)}</code>`
        return `<code class="long-name">${escape(text).replace(/_(?=[^_])/g, '_<wbr>')}</code>`
      },
      code({ text }) {
        return `<pre><code>${escape(text)}\n</code></pre>\n`
      },
      heading({ tokens, depth }) {
        const html = this.parser.parseInline(tokens)
        const id = prefix + slugger.slug(plain(html))
        headings.push({ depth, id, html })
        // In the single file, parts are h1 and pages h2.
        const level = single ? Math.min(depth + 1, 6) : depth
        const anchor = single ? '' : ` <a class="anchor" href="#${id}" aria-label="Link to this section" data-pagefind-ignore>#</a>`
        return `<h${level} id="${id}">${html}${anchor}</h${level}>\n`
      },
      link({ href, tokens }) {
        const html = this.parser.parseInline(tokens)
        const url = linkUrl(href)
        return url === null ? `<span class="pending" title="This page is not written yet">${html}</span>` : `<a href="${escape(url)}">${html}</a>`
      },
      image({ href, text }) {
        if (href.startsWith('figures/') || href.includes('/figures/')) {
          const file = join(DOCS, posix.join(posix.dirname(page.id), href))
          if (file.endsWith('.svg') && existsSync(file)) {
            return figure(readFileSync(file, 'utf8'), `fig-${fileId(page.id)}-${figures++}`, text, styles)
          }
        }
        const target = resolveLink(page, href)
        const url = target.kind === 'file' || target.kind === 'external' ? target.url : href
        return `<img src="${escape(url)}" alt="${escape(text)}">`
      },
      table(token) {
        const inline = (cell: Tokens.TableCell) => this.parser.parseInline(cell.tokens)
        let head = token.header.map((cell) => ({ html: inline(cell), source: cell.text }))
        let body = token.rows.map((row) => row.map((cell) => ({ html: inline(cell), source: cell.text })))
        // A table that repeats its columns side by side (the events) becomes one list in the site.
        const width = head.findIndex((cell, i) => i > 0 && cell.source === head[0].source)
        if (!single && width > 0 && head.every((cell, i) => cell.source === head[i % width].source)) {
          const slices = []
          for (let at = 0; at < head.length; at += width) slices.push(...body.map((row) => row.slice(at, at + width)))
          body = slices.filter((row) => row.some((cell) => cell.source))
          body.sort((a, b) => a[0].source.localeCompare(b[0].source, 'en', { numeric: true }))
          head = head.slice(0, width)
        }
        const big = body.length > BIG
        const lines = body.map((row) => {
          const names = row.flatMap((cell) => codeNames(cell.source))
          let attr = ''
          if (big || names.length) {
            // The anchor is after the row's name: that of a definition, tile register or event (they begin with a
            // capital letter), else the first code span that is not a number.
            const key = names.find((n) => /^[A-Z]\w+$/.test(n)) ?? names.find((n) => !/^0x/.test(n)) ?? names[0] ?? plain(row[0].html)
            const id = rowId(key)
            attr = ` id="${id}"`
            if (names.length) rows.push({ names, first: codeNames(row[0].source), id })
          }
          const cells = row.map((cell) => `<td${widthClass(cell.html)}>${cell.html}</td>`)
          return `<tr${attr}>${cells.join(' ')}</tr>`
        })
        // A column without a heading has no header cell, and a table without any has no header row.
        const header = head
          .map((cell) => (cell.html ? `<th scope="col"${widthClass(cell.html)}>${cell.html}</th>` : '<td></td>'))
          .join(' ')
        const thead = head.some((cell) => cell.html) ? `<thead><tr>${header}</tr></thead>\n` : ''
        // In the search of the text, a long table counts less than the prose that says what its words mean.
        return `<div class="table-wrap"${big ? ' data-big data-pagefind-weight="0.3"' : ''}><table>${thead}<tbody>\n${lines.join('\n')}\n</tbody></table></div>\n`
      },
    },
  })
  const html = marked.parse(markdown, { async: false })
  return { html, headings, rows }
}

/**
 * How a cell of a table takes its width: a short one is not broken, one of prose keeps a width that can be read. What
 * then does not fit makes the table scroll.
 */
function widthClass(html: string): string {
  const { length } = plain(html)
  return length > 60 ? ' class="text"' : length <= 24 ? ' class="short"' : ''
}

/** The names in the code spans of a cell; "`x0` .. `x11`" stands for all of x0 to x11. */
function codeNames(cell: string): string[] {
  const names = [...cell.matchAll(/`([^`]+)`/g)].map((m) => m[1].replace(/\\\|/g, '|'))
  for (const m of cell.matchAll(/`([a-zA-Z_]+)(\d+)` (?:\.\.|to|-) `\1(\d+)`|`([a-zA-Z_]+)(\d+)`-`\4(\d+)`/g)) {
    const [name, from, to] = m[1] ? [m[1], +m[2], +m[3]] : [m[4], +m[5], +m[6]]
    for (let i = from + 1; i < to && i < from + 64; i++) names.push(name + i)
  }
  return names
}

/** A line of Markdown without blocks: the texts of the front matter. */
export function inline(text: string): string {
  return new Marked({ gfm: true }).parseInline(text, { async: false })
}
