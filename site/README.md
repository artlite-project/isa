# The site

The pages of `../docs/aie2p` as https://artlite-project.github.io/isa/: static HTML made by Astro, the search in the
text by Pagefind. Nothing is loaded from another host.

## Commands

Node 24 or newer, in this folder:

| command | what |
|---|---|
| `npm ci` | install |
| `npm run dev` | a server that reloads when a page or the data changes (no search in the text) |
| `npm run build` | the site in `dist/`, without the PDF |
| `npm run pdf` | `dist/download/aie2p.pdf`, printed from the single HTML file |
| `npm run check` | dead links and anchors, sideways scrolling at 360 px, contrast (axe-core); exit code 1 on a fault |
| `npm run test:search` | the search, in a browser |
| `npm run preview` | serves `dist/` at http://127.0.0.1:4321/isa/ |

`pdf`, `check` and `test:search` need Chrome or Chromium: set `CHROME_PATH` if it is not in a usual place.

## How it is put together

The site reads `../docs/aie2p` and `../data/aie2p` and writes nothing there. The pages of `nav.yaml` come first, then
the instruction pages (those with `mnemonics` in their front matter) by group. A page that `nav.yaml` lists and that
is not there is skipped with a warning, and links to it are shown as text.

| file | what |
|---|---|
| `src/lib/docs.ts` | the pages and their order; the address of the site and its titles |
| `src/lib/markdown.ts` | Markdown to HTML (marked): links between pages, GitHub's anchors, tables, anchors of rows |
| `src/lib/figure.ts` | an SVG figure inline, its style kept to itself and following the switch of light and dark |
| `src/lib/pages.ts` | the head of an instruction page, from its front matter |
| `src/lib/names.ts` | the names the search knows (`search/names.json`) |
| `src/lib/single.ts` | the single HTML and Markdown files and `llms.txt` |
| `src/layouts/` | the frame of a page and the list at the left |
| `src/pages/` | one file for each kind of address |
| `src/client/` | the scripts of a page: menu, theme, tables, search |
| `src/styles/` | `document.css` (the text), `site.css` (the frame), `single.css` (the single file and the PDF) |
| `scripts/` | the PDF, the check, the test of the search, the sizes on the page "Downloads" |

- Every address starts with `/isa/`, the `base` of `astro.config.mjs` and `BASE` in `docs.ts`, which the scripts read too.
- Another generation gets a folder beside `aie2p` in `docs/`, `data/` and `src/pages/`; `docs.ts` reads only `aie2p`.
- The events tables repeat their columns side by side in the Markdown; a page of the site shows one list of them.
- Tables with more than 25 rows get a filter and sorting (`BIG` in `markdown.ts`).
- The workflow `.github/workflows/pages.yml` runs the checks of `../tools`, then `build`, `pdf` and `check`, and
  publishes from `main`.
