// Tables: a box that scrolls can be reached with the keyboard; big tables get a filter, sorting and headings that stay.

const collator = new Intl.Collator('en', { numeric: true })

/** The value by which a cell sorts: a number (hexadecimal too) where it begins with one, else its text. */
function key(cell: HTMLTableCellElement): number | string | null {
  const text = cell.textContent!.trim()
  if (text === '' || text === '-') return null
  const number = /^-?(0x[0-9a-f]+|\d+(\.\d+)?)/i.exec(text)
  if (!number) return text
  return (text.startsWith('-') ? -1 : 1) * Number(number[1])
}

function compare(a: number | string | null, b: number | string | null): number {
  if (typeof a === 'number' && typeof b === 'number') return a - b
  // Numbers before texts.
  if (typeof a === 'number') return -1
  if (typeof b === 'number') return 1
  return collator.compare(a!, b!)
}

function enhance(wrap: HTMLElement): void {
  const body = wrap.querySelector('tbody')!
  const rows = [...body.rows]
  // (a column without a heading has a plain cell there, which keeps its place)
  const headers = [...wrap.querySelectorAll<HTMLTableCellElement>('thead tr > *')]

  const tools = document.createElement('div')
  tools.className = 'table-tools'
  const input = document.createElement('input')
  input.type = 'search'
  input.placeholder = 'Filter the rows'
  input.setAttribute('aria-label', 'Filter the rows of the table below')
  input.autocomplete = 'off'
  input.spellcheck = false
  const count = document.createElement('span')
  count.setAttribute('aria-live', 'polite')
  count.textContent = `${rows.length} rows`
  tools.append(input, count)
  wrap.before(tools)

  let texts: string[] | undefined
  const filter = () => {
    texts ??= rows.map((row) => Array.from(row.cells, (c) => c.textContent).join(' ').toLowerCase())
    const words = input.value.toLowerCase().split(/\s+/).filter(Boolean)
    let shown = 0
    rows.forEach((row, i) => {
      const hide = !words.every((w) => texts![i].includes(w))
      if (row.hidden !== hide) row.hidden = hide
      if (!hide) shown++
    })
    count.textContent = words.length ? `${shown} of ${rows.length} rows` : `${rows.length} rows`
  }
  input.addEventListener('input', filter)
  // A link to a row that the filter hides: all rows come back.
  addEventListener('hashchange', () => {
    const row = body.querySelector<HTMLElement>(':target')
    if (!row?.closest('tr')!.hidden) return
    input.value = ''
    filter()
    row.scrollIntoView()
  })

  headers.forEach((header, column) => {
    if (header.tagName !== 'TH') return
    const button = document.createElement('button')
    button.type = 'button'
    button.append(...header.childNodes)
    header.append(button)
    let keys: (number | string | null)[] | undefined
    button.addEventListener('click', () => {
      // Ascending, descending, then the order of the page again.
      const before = header.getAttribute('aria-sort')
      const sort = before === 'ascending' ? 'descending' : before === 'descending' ? null : 'ascending'
      for (const h of headers) h.removeAttribute('aria-sort')
      const order = rows.map((_, i) => i)
      if (sort) {
        header.setAttribute('aria-sort', sort)
        keys ??= rows.map((row) => key(row.cells[column]))
        const sign = sort === 'ascending' ? 1 : -1
        order.sort((a, b) => {
          const x = keys![a]
          const y = keys![b]
          // Empty cells stay at the end both ways.
          if (x === null || y === null) return x === y ? a - b : x === null ? 1 : -1
          return sign * compare(x, y) || a - b
        })
      }
      const all = document.createDocumentFragment()
      for (const i of order) all.append(rows[i])
      body.append(all)
    })
  })
}

const wraps = [...document.querySelectorAll<HTMLElement>('.table-wrap')]
for (const wrap of wraps) if (wrap.hasAttribute('data-big')) enhance(wrap)

const sizes = new ResizeObserver((entries) => {
  for (const { target } of entries) {
    const wrap = (target.closest('.table-wrap') ?? target) as HTMLElement
    const fits = wrap.firstElementChild!.getBoundingClientRect().width <= wrap.clientWidth + 1
    wrap.classList.toggle('fits', fits)
    wrap.classList.toggle('scrolls', !fits)
    if (fits) wrap.removeAttribute('tabindex')
    else wrap.tabIndex = 0
  }
})
for (const wrap of wraps) {
  sizes.observe(wrap)
  sizes.observe(wrap.firstElementChild!)
}
for (const box of document.querySelectorAll<HTMLElement>('pre, .figure')) if (box.scrollWidth > box.clientWidth) box.tabIndex = 0

// The filter boxes move the text down: go to the linked row again.
const linked = location.hash && document.getElementById(decodeURIComponent(location.hash.slice(1)))
if (linked) requestAnimationFrame(() => requestAnimationFrame(() => linked.scrollIntoView()))

export {}
