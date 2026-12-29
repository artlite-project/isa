# isa

Documentation of the AIE2P instruction set (the cores of AMD's Ryzen AI NPUs): Markdown in `docs/`, facts as JSON in `data/`, generators and checks in `tools/`, the website in `site/`.

## Looking something up

- An instruction: `docs/aie2p/instructions/<page>.md`; `grep -rl "vlda.ups.2x" docs` finds the page of a mnemonic, a register, an address (`0x340D0`), an event or a builtin.
- What spans several instructions: `docs/aie2p/core/` (timing, hazards, memory, control flow, locks, streams, FIFOs, arithmetic, events); what surrounds the core: `docs/aie2p/tile/`.
- For a program: `data/aie2p/*.json`, described in `data/README.md`.
- Cycles: the issue cycle is cycle 1, a result of cycle c is there for reads from t + c on (`docs/aie2p/notation.md`).

## Changing something

- **`data/` is the source of every number in a table.** Correct it there, then run `python tools/tables.py`; never edit between `<!-- table: ... -->` and `<!-- end table -->`.
- Figures are drawn by `tools/figures/`; run `python tools/draw.py`, never edit an SVG.
- `python tools/tables.py --check && python tools/draw.py --check && python tools/check.py` have to pass; the site's own checks are in `site/README.md`.
- A new page needs `title` and `summary` in its front matter and an entry in `docs/aie2p/nav.yaml`.

## Rules for the text

- Present tense, plain English, the rule first, then exceptions. What the hardware does, not how somebody found out.
- A statement is measured, unless it says otherwise ("AM027 says", "probably"). It holds for the chips that `docs/aie2p/coverage.md` lists; what was not tried is said.
- One fact has one place, other pages link to it.
- Differences to other sources only in `docs/aie2p/differences.md`, with the version of the source.
- Nothing copied from AMD's manuals or register reference (AM020, AM025, AM027, AM029), and nothing that was read from AMD's firmware image.
