"""Draws the figures into docs/aie2p/figures.

    python tools/draw.py            # writes those that changed
    python tools/draw.py --check    # fails if one is not as the data and the drawing code say"""

from __future__ import annotations

import sys

from common import DOCS
from figures import from_data, memory, of_core, of_instructions, registers, tile, timing

SOURCES = [from_data, registers, timing, memory, tile, of_core, of_instructions]


def main() -> int:
    stale, names = [], set()
    for source in SOURCES:
        for name, figure in source.all_figures():
            path = DOCS / "figures" / f"{name}.svg"
            names.add(path)
            text = figure.svg()
            if not path.exists() or path.read_text(encoding="utf-8") != text:
                stale.append(name)
                if "--check" not in sys.argv:
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_text(text, encoding="utf-8")
    extra = [p for p in (DOCS / "figures").rglob("*.svg") if p not in names]
    for p in extra:
        print(f"{p.relative_to(DOCS)}: nothing draws it")
    print(f"{len(names)} figures, {len(stale)} {'stale' if '--check' in sys.argv else 'written'}")
    return 1 if extra or ("--check" in sys.argv and stale) else 0


if __name__ == "__main__":
    sys.exit(main())
