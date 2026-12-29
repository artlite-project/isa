# The AIE2P instruction set

AIE2P is the vector core of the NPU in AMD's Ryzen AI processors (XDNA 2: Strix Point, Strix Halo, Krackan). This repository documents what its instructions do: every
operand, every bit of the encoding, every cycle, and what goes wrong when two of them meet.

**Read it at https://artlite-project.github.io/isa/**, or here as Markdown: [docs/aie2p](docs/aie2p/index.md).

| | |
|---|---|
| [Instructions](docs/aie2p/instructions/index.md) | 119 pages for 901 forms: operation, corner cases, timing, encoding, conflicts |
| [The core](docs/aie2p/core/timing.md) | pipeline, memory banks, locks, streams, loops, arithmetic, events |
| [The tile](docs/aie2p/tile/registers.md) | registers, DMA, control packets, trace, faults |
| [Differences](docs/aie2p/differences.md) | where the hardware does not do what other sources say |
| [Coverage](docs/aie2p/coverage.md) | which chips, what was tested, what was not |
| [Data](data/README.md) | the same facts as JSON, for assemblers, simulators and other tools |

## What it rests on

The statements are measured on hardware unless they say otherwise. So far that is one chip: **Strix Halo**. Strix Point and Krackan have the same core generation and are **not
tested**; one [multiplier mode](docs/aie2p/instructions/vmul.md#modes-that-no-intrinsic-uses) is known to differ on Krackan. If you have one, [`art-tools check`](https://github.com/artlite-project/art-tools) compares it with this documentation and writes a report that you can attach to an issue
there.

This is not a document of AMD, and nothing here is a promise about a later chip or firmware.

## Working on it

```bash
pip install pyyaml
python tools/tables.py     # the tables that come from data/, into the pages
python tools/draw.py       # the figures
python tools/check.py      # links, front matter, definitions, stale tables
cd site && npm ci && npm run dev
```

Corrections are welcome: a number of a table is corrected in `data/`, a text in `docs/`. [AGENTS.md](AGENTS.md) has the rules for both.

## Licences

The text and the figures (`docs/`) are under [CC BY 4.0](LICENSE). The data, the tools and the code of the site (`data/`, `tools/`, `site/`) are under
[Apache-2.0 WITH LLVM-exception](LICENSES/Apache-2.0-with-LLVM-exception.txt). [NOTICE](NOTICE) names the works that the data builds on.
