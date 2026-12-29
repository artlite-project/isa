// The rendered pages, the head of an instruction page and the index of names.
import { docs, once, pageUrl, shortMnemonics, type Page } from './docs'
import { escape, fileId, inline, render, type Rendered } from './markdown'

const cache = once(() => new Map<string, Rendered>())

export function rendered(page: Page): Rendered {
  const all = cache()
  let result = all.get(page.id)
  if (!result) all.set(page.id, (result = render(page, page.body)))
  return result
}

/** From a name to the row of a page's tables that holds it, rather in its first cell than in another. */
export function rowsOf(page: Page): Map<string, string> {
  const map = new Map<string, string>()
  const { rows } = rendered(page)
  for (const row of rows) for (const name of row.first) if (!map.has(name)) map.set(name, row.id)
  for (const row of rows) for (const name of row.names) if (!map.has(name)) map.set(name, row.id)
  return map
}

/** What the front matter of an instruction page says, above its text. */
export function facts(page: Page, { single = false } = {}): string {
  const { front } = page
  if (!page.instruction) return ''
  const link = (id: string, anchor: string | undefined, html: string) => {
    if (!docs().pages.has(id)) return html
    // The rows of tables have anchors in the site only.
    const url = single ? `#${fileId(id)}` : pageUrl(id) + (anchor ? `#${anchor}` : '')
    return `<a href="${url}">${html}</a>`
  }
  const registerPage = docs().pages.get('registers')
  const registerRows = registerPage && rowsOf(registerPage)
  const registers = (map: Record<string, string> = {}) => {
    const items = Object.entries(map).map(([name, text]) => {
      const row = registerRows?.get(name)
      return `<li>${row ? link('registers', row, `<code>${escape(name)}</code>`) : `<code>${escape(name)}</code>`}: ${inline(String(text))}</li>`
    })
    return items.length ? `<ul>${items.join('')}</ul>` : 'none'
  }
  const code = (list: string[] = []) => list.map((x) => `<code>${escape(x)}</code>`).join(' ') || 'none'
  const also = (front.see_also ?? []).map((stem) => {
    const other = docs().pages.get(`instructions/${stem}`)
    if (!other) return `<li>${escape(stem)}</li>`
    const label = shortMnemonics(other.front.mnemonics ?? [], 30) || stem
    return `<li>${link(other.id, undefined, `<code>${escape(label)}</code>`)} <span>${escape(other.front.title)}</span></li>`
  })
  const index = docs().pages.get('instructions/index')
  const group = index && rendered(index).headings.find((h) => h.html === escape(front.group ?? ''))
  const rows: [string, string][] = [
    ['Control registers', registers(front.control)],
    ['Status registers', registers(front.status)],
    ['API names', code(front.api)],
    ['Group', group ? link(index!.id, group.id, group.html) : escape(front.group ?? '')],
    ['See also', also.length ? `<ul class="also">${also.join('')}</ul>` : 'none'],
  ]
  return `<dl class="facts">${rows.map(([k, v]) => `<div><dt>${k}</dt><dd>${v}</dd></div>`).join('')}</dl>`
}

/** The mnemonics and the summary below the title. */
export function lead(page: Page): string {
  const mnemonics = page.front.mnemonics?.map((m) => `<code>${escape(m)}</code>`).join(' ')
  return `${mnemonics ? `<p class="mnemonics">${mnemonics}</p>` : ''}<p class="summary">${inline(page.front.summary)}</p>`
}
