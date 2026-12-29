"""Figures that the data determines: encodings, bundles, shuffle modes, multiplier modes."""

from __future__ import annotations

import re
from collections.abc import Iterator

from common import DOCS, instructions_of, load, read_page
from tables import SLOTS, distinct, lanes

from figures.svg import Figure

FIELDS = "abcdefg"
SLOT_COLOUR = dict(zip(SLOTS, ("a", "f", "b", "c", "d", "g", "e", "none"), strict=True))


def runs(encoding: str) -> list[tuple[str, int, int]]:
    """"d[1] d[0] 0" -> [("d", 1, 2), ("0", 0, 1)]: field, its highest bit here, bits."""
    out: list[tuple[str, int, int]] = []
    for b in encoding.split():
        m = re.fullmatch(r"(\w+)\[(\d+)\]", b)
        name, bit = (m[1], int(m[2])) if m else (b, 0)
        if m and out and out[-1][0] == name and out[-1][1] - out[-1][2] == bit:
            out[-1] = (name, out[-1][1], out[-1][2] + 1)
        else:
            out.append((name, bit, 1))
    return out


def encodings() -> Iterator[tuple[str, Figure]]:
    """Per instruction page: its forms, one below the other, bit by bit."""
    ins = load("instructions")
    for path in sorted((DOCS / "instructions").glob("*.md")):
        names = instructions_of(read_page(path))
        if not names:
            continue
        slots = distinct([ins[n]["slot"] for n in names])
        widths = {s: next(len(ins[n]["encoding"].split()) for n in names if ins[n]["slot"] == s) for s in slots}
        fields = distinct([f for n in names for f, _, _ in runs(ins[n]["encoding"]) if len(f) > 1 or f not in "01x"])
        colour = {f: FIELDS[k % len(FIELDS)] for k, f in enumerate(fields)}
        cell, high = 17, 18
        left = 14
        right = max(len(n) for n in names) * 6.1 + 24
        f = Figure(left + max(widths.values()) * cell + right, 0, f"Bit by bit, the encoding of each form of {', '.join(read_page(path).front['mnemonics'])}")
        y = 10.0
        for s in slots:
            w = widths[s]
            f.text(left, y + 10, f"slot {s}", "t s q")
            for b in range(w):
                f.text(left + (w - 1 - b) * cell + cell / 2, y + 22, str(b), "xs q", "middle")
            y += 26
            for n in names:
                if ins[n]["slot"] != s:
                    continue
                x = float(left)
                for name, top, count in runs(ins[n]["encoding"]):
                    if name in ("0", "1", "x"):
                        f.cell(x, y, cell, high, name if name != "x" else "", "none", "s")
                        if name == "x":
                            f.line(x + 3, y + high - 3, x + cell - 3, y + 3)
                    else:
                        low = top - count + 1
                        whole = sum(c for m, _, c in runs(ins[n]["encoding"]) if m == name) == count
                        f.cell(x, y, count * cell, high, name if whole else f"{name}[{top}:{low}]" if count > 1 else f"{name}[{top}]", colour[name], "s")
                    x += count * cell
                f.text(x + 8, y + 13, n, "s")
                y += high + 3
            y += 8
        f.height = y
        yield f"encoding/{path.stem}", f


def bundles() -> Iterator[tuple[str, Figure]]:
    """All formats: what lies where, one row each, by length."""
    left, cell, high = 14, 6, 13
    f = Figure(left * 2 + 128 * cell + 10, 0, "Where each slot's word lies in the 77 bundle formats")
    y = 12.0
    x = float(left)
    for s in SLOTS[:-1]:
        f.rect(x, y, 14, 10, SLOT_COLOUR[s])
        f.text(x + 19, y + 9, s, "s")
        x += 56
    f.rect(x, y, 14, 10, "h")
    f.text(x + 19, y + 9, "bits that give the length and the format", "t s")
    y += 24
    formats = sorted(load("bundles")["formats"].values(), key=lambda v: (v["bits"], len(v["slots"]), sorted(SLOTS.index(s) for s in v["slots"])))
    for size in range(16, 129, 16):
        f.text(left, y + 9, f"{size // 8} bytes, bits {size - 1} to 0", "t s q")
        y += 13
        for v in formats:
            if v["bits"] != size:
                continue
            x = float(left)
            for name, _, count in runs(v["encoding"].replace("nop[0]", "x")):
                kind = "h" if name in ("0", "1") else "none" if name == "x" else SLOT_COLOUR[name]
                f.cell(x, y, count * cell, high, name if len(name) > 1 else "", kind, "s")
                x += count * cell
            y += high + 2
        y += 8
    f.height = y
    yield "bundles", f


def shuffle_modes() -> Iterator[tuple[str, Figure]]:
    """Each mode as the row of its result: a's lanes in one colour, b's in another, darker from the first to the last."""
    modes = load("shuffle_modes")["modes"]
    for name, two in (("shuffle-two-inputs", True), ("shuffle-one-input", False)):
        rows = [(k, m) for k, m in enumerate(modes) if (m["rows"] * m["columns"] * m["bits"] == 1024) == two]
        left, wide, high, label = 14, 704, 18, 118
        f = Figure(left * 2 + label + wide, 0, f"The source lanes of the result in the {len(rows)} modes that read {'both operands' if two else 'the first operand'}")
        y = 12.0
        for kind, text, x in (("a", "a", 0), *((("b", "b", 1),) if two else ())):
            n = 8
            f.text(left + label + x * 200, y + 11, text, "w")
            for k in range(n):
                f.rect(left + label + x * 200 + 14 + k * 18, y, 18, 14, kind, opacity=0.25 + 0.75 * k / (n - 1))
        f.text(left + label + 14 + 144 + (200 if two else 0) + 12, y + 11, "first lane to last lane", "t s q")
        y += 26
        for k, m in rows:
            src, n = lanes(m), 512 // m["bits"]
            f.text(left, y + 13, f"{k:2d} {m['name'].removeprefix('T')}", "s")
            fits = max(len(str(lane)) for lane in src) * 4.9 <= wide / n - 1
            for j, lane in enumerate(src):
                own = lane % n
                f.cell(left + label + j * wide / n, y, wide / n, high, str(lane) if fits else "", "a" if lane < n else "b", "s", opacity=0.25 + 0.75 * own / max(n - 1, 1))
            y += high + 3
        f.height = y + 8
        yield name, f


def columns(indices: list[list[int]], count: int) -> int:
    """Elements per row, so that what one lane reads is a row or a column of the grid."""
    first = indices[0]
    run = next((k for k in range(1, len(first)) if first[k] != first[0] + k), len(first))
    if run > 2:
        return min(run, 16)
    if run == 2 and len(first) == 2 and set(indices[3]) == set(first):  # a matrix of two columns
        return 2
    step = first[1] - first[0] if len(first) > 1 else 1
    return step if step in (4, 8, 16) else 16 if count > 64 else 8


def grid(f: Figure, x: float, y: float, *, count: int, wide: int, marks: dict[int, str], used: set[int]) -> tuple[float, float]:
    """`count` elements, `wide` in a row, element 0 at the top left; an element with two marks is cut in two. Returns its size."""
    c = 9
    for k in range(count):
        px, py = x + k % wide * c, y + k // wide * c
        kinds = marks.get(k, "")
        f.rect(px, py, c, c, kinds[0] if kinds else "h" if k in used else "none")
        if len(kinds) > 1:
            f.path(f"M{px + c} {py}V{py + c}H{px}z", kinds[1])
    return wide * c, -(-count // wide) * c


def multiplier_modes() -> Iterator[tuple[str, Figure]]:
    """Per mode: which elements of the two operands lane 0 and the last lane sum up."""
    data = load("multiplier_modes")
    for name, sparse in (("multiplier-modes", False), ("multiplier-modes-compressed", True)):
        same: dict[str, list[str]] = {}
        for k, m in data.items():
            if bool(m["sparse"]) == sparse:
                same.setdefault(repr((m["x"], m["y"], m["acc"], [[t[:2] for t in lane] for lane in m["terms"]])), []).append(k)
        gap, left, panel = 26, 14, 505
        f = Figure(left + 2 * panel, 0, "The elements of x and y that lane 0 and the last lane of each mode multiply and add")
        f.rect(left, 12, 12, 12, "a")
        f.text(left + 18, 22, "lane 0 and what it reads", "t s")
        f.rect(left + 170, 12, 12, 12, "b")
        f.text(left + 188, 22, "the last lane and what it reads", "t s")
        f.rect(left + 370, 12, 12, 12, "h")
        f.text(left + 388, 22, "read by other lanes", "t s")
        f.rect(left + 520, 12, 12, 12, "none")
        f.text(left + 538, 22, "not read", "t s")
        y, tall = 44.0, 0.0
        for at, names in enumerate(same.values()):
            m = data[names[0]]
            if at % 2 == 0 and at:
                y, tall = y + tall + 40, 0.0
            x = left + at % 2 * panel
            terms = [t for t in m["terms"] if t]
            last = len(terms) - 1
            words = [tuple(map(int, n.split(","))) for n in names]
            f.text(x, y, "  ".join(names), "w")
            f.text(x + panel - 30, y, " ".join(f"0x{a << 1 | b << 3 | v << 5:02X}" for a, b, v in words), "s q", "end")
            for part, bits, total in ((0, m["x"], 1024 // m["x"]), (1, m["y"], 1024 // m["y"]), (None, m["acc"], len(terms))):
                if part is None:
                    wide = next((k for k in range(1, len(terms)) if {t[0] for t in terms[k]} != {t[0] for t in terms[0]}), 1)
                    marks, used, count = {0: "a", last: "b"}, set(range(total)), total
                    wide = wide if wide >= 4 else 8
                else:
                    index = [[t[part] for t in lane] for lane in terms]
                    used = {i for lane in index for i in lane}
                    count = total if max(used) >= total // 2 else total // 2
                    wide = columns(index, count)
                    marks = {i: "a" * (i in index[0]) + "b" * (i in index[last]) for i in {*index[0], *index[last]}}
                f.text(x, y + 14, f"{'xy'[part] if part is not None else 'lanes'}, {bits} bit", "t s q")
                w, h = grid(f, x, y + 19, count=count, wide=wide, marks=marks, used=used)
                tall = max(tall, h)
                x += w + gap
        f.height = y + tall + 32
        yield name, f


def all_figures() -> Iterator[tuple[str, Figure]]:
    yield from encodings()
    yield from bundles()
    yield from shuffle_modes()
    yield from multiplier_modes()
