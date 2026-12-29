// An SVG figure, inline in a page. Its root has class "fig"; its style sets custom properties in ".fig { ... }" and
// overrides them in "@media (prefers-color-scheme: dark) { .fig { ... } }". Inline, a style applies to the whole
// document: every selector is bound to the figures that have this very style, which the document then holds once, and
// the two sets of properties are repeated for an explicit choice of the theme.
import { createHash } from 'node:crypto'
import { escape } from './markdown'

interface Rule {
  selector: string
  body: string
}

/** The blocks of a style sheet at one level. */
function rules(css: string): Rule[] {
  const out: Rule[] = []
  let depth = 0
  let start = 0
  let open = 0
  for (let i = 0; i < css.length; i++) {
    if (css[i] === '{' && depth++ === 0) open = i
    if (css[i] === '}' && --depth === 0) {
      out.push({ selector: css.slice(start, open).trim(), body: css.slice(open + 1, i).trim() })
      start = i + 1
    }
  }
  return out
}

/** The selectors bound to the figures of one style: ".fig text" -> ".figs-ab12 text". */
function bind(selector: string, scope: string): string[] {
  return selector.split(',').map((part) => {
    const one = part.trim()
    const root = /^(svg\.fig|\.fig|:root|svg)(?![\w-])/
    return root.test(one) ? one.replace(root, `.${scope}`) : `.${scope} ${one}`
  })
}

function scopeStyle(css: string, scope: string): string {
  const out: string[] = []
  const write = (selectors: string[], body: string) => out.push(`${selectors.join(', ')} { ${body} }`)
  // On screen only: paper is light.
  const themed = (theme: string, selectors: string[], body: string) =>
    out.push(`@media screen { ${selectors.map((s) => `:root[data-theme="${theme}"] ${s}`).join(', ')} { ${body} } }`)
  for (const rule of rules(css.replace(/\/\*[\s\S]*?\*\//g, ''))) {
    if (rule.selector.startsWith('@media') && rule.selector.includes('prefers-color-scheme')) {
      const theme = rule.selector.includes('dark') ? 'dark' : 'light'
      const inner = rules(rule.body)
      const query = rule.selector.replace(/^@media\s*\(/, '@media screen and (')
      out.push(`${query} { ${inner.map((r) => `${bind(r.selector, scope).join(', ')} { ${r.body} }`).join(' ')} }`)
      for (const r of inner) themed(theme, bind(r.selector, scope), r.body)
    } else if (rule.selector.startsWith('@')) {
      out.push(`${rule.selector} { ${rule.body} }`)
    } else {
      const selectors = bind(rule.selector, scope)
      write(selectors, rule.body)
      // The properties again for an explicit choice of the light theme, which has to win over the dark system.
      if (/(^|;)\s*--/.test(rule.body)) themed('light', selectors, rule.body)
    }
  }
  return out.join('\n')
}

/**
 * The figure for a place in a page. "id" makes the ids inside it unique, "styles" holds the styles that the document
 * has already.
 */
export function figure(source: string, id: string, alt: string, styles: Set<string>): string {
  let svg = source.slice(source.indexOf('<svg')).trim()
  // The ids inside the figure get its name, so that two figures of a page do not share them.
  const ids = [...svg.matchAll(/\sid="([^"]+)"/g)].map((m) => m[1])
  for (const old of ids) {
    svg = svg
      .replaceAll(`id="${old}"`, `id="${id}-${old}"`)
      .replaceAll(`url(#${old})`, `url(#${id}-${old})`)
      .replaceAll(`href="#${old}"`, `href="#${id}-${old}"`)
  }
  const sheets: string[] = []
  svg = svg.replace(/<style[^>]*>([\s\S]*?)<\/style>/g, (_all, css: string) => {
    sheets.push(css.replace(/<!\[CDATA\[|\]\]>/g, ''))
    return ''
  })
  const css = sheets.join('\n')
  const scope = `figs-${createHash('sha256').update(css).digest('hex').slice(0, 8)}`
  const style = css && !styles.has(scope) ? `<style>${scopeStyle(css, scope)}</style>` : ''
  styles.add(scope)

  const root = /^<svg[^>]*>/.exec(svg)![0]
  const attribute = (name: string) => new RegExp(`\\s${name}="([^"]*)"`).exec(root)?.[1]
  const label = attribute('aria-label') ?? escape(alt)
  const width = parseFloat(attribute('width') ?? attribute('viewBox')?.split(/\s+/)[2] ?? '0')
  let tag = root.replace(/\s(id|class|role|aria-label)="[^"]*"/g, '')
  tag = tag.replace(/^<svg/, `<svg class="${attribute('class') ?? 'fig'} ${scope}" role="img" aria-label="${label}"`)
  // The width is for the style sheet: a wide figure shrinks to the page, but not until its text cannot be read.
  return `<span class="figure" style="--width: ${width}px" data-pagefind-ignore>${style}${tag}${svg.slice(root.length).replace(/\n\s*\n/g, '\n')}</span>`
}
