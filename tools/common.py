"""What the tools share: the data, the pages, the names of registers."""

from __future__ import annotations

import functools
import json
import re
from dataclasses import dataclass
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
DOCS, DATA = ROOT / "docs" / "aie2p", ROOT / "data" / "aie2p"


@functools.cache
def load(name: str) -> dict | list:
    return json.loads((DATA / f"{name}.json").read_text(encoding="utf-8"))


@dataclass
class Page:
    path: Path
    front: dict
    body: str

    @property
    def stem(self) -> str:
        return self.path.stem


def read_page(path: Path) -> Page:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        return Page(path, {}, text)
    head, body = text[4:].split("\n---\n", 1)
    return Page(path, yaml.safe_load(head), body)


def pages(folder: str = "") -> list[Page]:
    """All pages of the documentation, or those of one folder, by path."""
    return [read_page(p) for p in sorted((DOCS / folder).rglob("*.md"))]


def instructions_of(page: Page) -> list[str]:
    """The definitions a page describes: its ``defs`` are names or patterns that match whole names."""
    return [n for d in page.front.get("defs", []) for n in load("instructions") if re.fullmatch(d, n)]


def split_name(reg: str) -> tuple[str, int] | None:
    """"dn3" -> ("dn", 3); None for a register without a number."""
    m = re.fullmatch(r"([a-zA-Z_]+?)(\d+)", reg)
    return (m[1], int(m[2])) if m else None


def ranges(names: list[str]) -> str:
    """Registers as text: `x0`-`x11`, `sp`."""
    out: list[str] = []
    groups: dict[str, list[int]] = {}
    for r in names:
        s = split_name(r)
        if s is None:
            groups.setdefault(r, [])
        else:
            groups.setdefault(s[0], []).append(s[1])
    for base, numbers in groups.items():
        if not numbers:
            out.append(f"`{base}`")
            continue
        numbers = sorted(set(numbers))
        start = numbers[0]
        for a, b in zip(numbers, [*numbers[1:], None], strict=True):
            if b != a + 1:
                out.append(f"`{base}{start}`" if a == start else f"`{base}{start}`-`{base}{a}`")
                start = b if b is not None else a
    return ", ".join(out)


def asm_name(reg: str) -> str:
    """A register as the pages write it: as the assembler, but control and status registers with their capitals."""
    return reg if re.match(r"(cr|sr)[A-Z]", reg) else load("registers").get(reg, {}).get("asm", reg)
