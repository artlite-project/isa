// The whole documentation as one HTML file and as one Markdown file, and llms.txt.
import { readdirSync } from 'node:fs'
import GithubSlugger from 'github-slugger'
import { AUTHOR, BASE, DATA, LICENCE, SITE, SUMMARY, TITLE, docs, once, type Page, type Section } from './docs'
import { escape, fileId, inline, plain, render, resolveLink } from './markdown'
import { facts, lead } from './pages'
import documentCss from '../styles/document.css?raw'
import singleCss from '../styles/single.css?raw'

/** The parts of the single files: those of nav.yaml, then a part for each group of instructions. */
export function sections(): Section[] {
  const { parts, groups } = docs()
  return [...parts, ...groups.map((g) => ({ title: `Instructions: ${g.title[0].toLowerCase()}${g.title.slice(1)}`, pages: g.pages }))]
}

export const singleHtml = once((): string => {
  const list = sections()
  const toc = list.map(
    (part, i) =>
      `<li><a href="#part-${i + 1}">${escape(part.title)}</a><ul>${part.pages
        .map((p) => `<li><a href="#${fileId(p.id)}">${escape(p.front.title)}</a></li>`)
        .join('')}</ul></li>`,
  )
  const styles = new Set<string>()
  const body = list.map((part, i) => {
    const pages = part.pages.map(
      (page) =>
        `<article id="${fileId(page.id)}"><h2>${escape(page.front.title)}</h2>\n${lead(page)}${facts(page, { single: true })}\n` +
        `${render(page, page.body, { single: true, styles }).html}</article>`,
    )
    return `<section><h1 id="part-${i + 1}">${escape(part.title)}</h1>\n${pages.join('\n')}</section>`
  })
  return `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="author" content="${AUTHOR}">
<title>${TITLE}</title>
<style>
${documentCss}
${singleCss}
</style>
</head>
<body>
<header class="cover"><p class="name">${TITLE}</p><p>${escape(SUMMARY)}</p><p>${AUTHOR}. ${LICENCE}.</p></header>
<nav class="contents" aria-label="Contents"><h2>Contents</h2><ol>${toc.join('\n')}</ol></nav>
<main>
${body.join('\n')}
</main>
</body>
</html>
`
})

/** The source without what is code, character for character: links are looked for only outside it. */
function maskCode(markdown: string): string {
  const blank = (text: string) => text.replace(/[^\n]/g, '_')
  return markdown.replace(/^```[\s\S]*?^```|(?<=\n\n)(?: {4}.*\n|\n)+|`[^`\n]*`/gm, blank)
}

/** Replaces the Markdown links of a text: "change" gets the target and returns the new one, or null for no link. */
function replaceLinks(markdown: string, change: (href: string) => string | null): string {
  const masked = maskCode(markdown)
  let out = ''
  let at = 0
  for (const m of masked.matchAll(/(!?)\[((?:[^[\]]|\[[^[\]]*\])*)\]\(([^)\s]+)\)/g)) {
    const whole = markdown.slice(m.index, m.index + m[0].length)
    const split = whole.lastIndexOf('](')
    const text = whole.slice(m[1].length + 1, split)
    const url = change(whole.slice(split + 2, -1))
    out += markdown.slice(at, m.index) + (url === null ? text : `${m[1]}[${text}](${url})`)
    at = m.index + m[0].length
  }
  return out + markdown.slice(at)
}

/** The text of a heading line as GitHub takes it for the anchor. */
const headingText = (line: string) => plain(inline(line))

/** The text of a page without the table comments and with its headings one level lower. */
function demote(markdown: string): string {
  return markdown
    .replace(/^<!-- (table: [\w -]+|end table) -->\n/gm, '')
    .split(/(^```[\s\S]*?^```)/m)
    .map((part, i) => (i % 2 ? part : part.replace(/^(#{1,5}) /gm, '#$1 ')))
    .join('')
    .trim()
}

function markdownFacts(page: Page): string {
  const { front } = page
  const out = [`*${front.summary}*`]
  if (!page.instruction) return out.join('\n')
  const code = (list: string[]) => list.map((x) => `\`${x}\``).join(', ')
  const registers = (map: Record<string, string> = {}) =>
    Object.entries(map).map(([name, text]) => `\`${name}\` (${text})`).join('; ') || 'none'
  const also = (front.see_also ?? [])
    .map((stem) => `[${docs().pages.get(`instructions/${stem}`)?.front.title ?? stem}](${stem}.md)`)
    .join(', ')
  out.push(
    '',
    `- Mnemonics: ${code(front.mnemonics ?? []) || 'none'}`,
    `- Control registers: ${registers(front.control)}`,
    `- Status registers: ${registers(front.status)}`,
    `- API names: ${front.api?.length ? code(front.api) : 'none'}`,
    `- See also: ${also || 'none'}`,
  )
  return out.join('\n')
}

export const singleMarkdown = once((): string => {
  const list = sections()
  // First all headings in their order, so that each gets the anchor that GitHub gives it in this one file.
  const slugger = new GithubSlugger()
  slugger.slug(TITLE)
  slugger.slug('Contents')
  const partAnchors: string[] = []
  const pageAnchors = new Map<string, string>()
  const headingAnchors = new Map<string, string>() // "page id#anchor in its file" -> anchor in the single file
  for (const part of list) {
    partAnchors.push(slugger.slug(headingText(part.title)))
    for (const page of part.pages) {
      pageAnchors.set(page.id, slugger.slug(headingText(page.front.title)))
      const own = new GithubSlugger()
      for (const { html } of render(page, page.body).headings) {
        headingAnchors.set(`${page.id}#${own.slug(plain(html))}`, slugger.slug(plain(html)))
      }
    }
  }

  const rewrite = (page: Page, text: string) =>
    replaceLinks(text, (href) => {
      const target = resolveLink(page, href)
      if (target.kind === 'external') return href
      if (target.kind === 'pending') return null
      if (target.kind === 'file') return SITE + target.url
      const anchor = target.anchor ? headingAnchors.get(`${target.id}#${target.anchor}`) : undefined
      return `#${anchor ?? pageAnchors.get(target.id)}`
    })

  const out = [`# ${TITLE}`, '', `${SUMMARY}`, '', `${AUTHOR}. ${LICENCE}.`, '', '## Contents', '']
  list.forEach((part, i) => {
    out.push(`- [${part.title}](#${partAnchors[i]})`)
    for (const page of part.pages) out.push(`  - [${page.front.title}](#${pageAnchors.get(page.id)})`)
  })
  for (const part of list) {
    out.push('', `# ${part.title}`)
    for (const page of part.pages) {
      out.push('', `## ${page.front.title}`, '', rewrite(page, markdownFacts(page)), '', rewrite(page, demote(page.body)))
    }
  }
  return out.join('\n') + '\n'
})

export const llmsText = once((): string => {
  const out = [`# ${TITLE}`, '', `> ${SUMMARY}`, '', `${AUTHOR}. ${LICENCE}. All pages in one file: ${SITE}${BASE}download/aie2p.md`]
  for (const part of sections()) {
    out.push('', `## ${part.title}`, '')
    for (const page of part.pages) out.push(`- [${page.front.title}](${SITE}${page.mdUrl}): ${page.front.summary}`)
  }
  out.push('', '## Data', '')
  for (const file of readdirSync(DATA, { recursive: true, encoding: 'utf8' }).sort()) {
    if (file.endsWith('.json')) out.push(`- [${file}](${SITE}${BASE}data/aie2p/${file.replaceAll('\\', '/')})`)
  }
  return out.join('\n') + '\n'
})
