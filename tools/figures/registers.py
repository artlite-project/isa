"""Figures about registers: what each name covers, the bytes of block floating point, the walks of the 2D and 3D address forms."""

from __future__ import annotations

from collections.abc import Iterator
from itertools import pairwise

from common import load

from figures.svg import Figure

LEFT = 14
MASK20 = 0xFFFFF


def leaves(name: str) -> set[str]:
    """The registers without parts that `name` is made of."""
    regs = load("registers")
    parts = regs[name].get("parts") if name in regs else None
    return {leaf for part in parts for leaf in leaves(part)} if parts else {name}


def divide(f: Figure, x: float, y: float, high: float) -> None:
    """Parts two cells of one colour: the cells' own line is faint on a dark fill."""
    f.rect(x - 1, y, 2, high, "paper", line=False)


def vector_registers() -> Figure:
    """A row per kind of register, a column per part: x, e and q number 0 and 1 and all that is made of them."""
    regs = load("registers")
    blocks = [("vector", "a", ["wl0", "wh0", "wl1", "wh1"], 80), ("exponents", "b", ["el0", "eh0", "el1", "eh1"], 37), ("mask", "c", ["ql0", "qh0", "ql1", "qh1"], 37)]
    rows = [[p for _, _, parts, _ in blocks for p in parts], ["x0", "x1", "e0", "e1", "q0", "q1"], ["y0"], ["ex0", "ex1"], ["ey0"], ["qx0", "qx1"], ["qy0"], ["qex0", "qex1"], ["qey0"]]
    high, gutter, gap = 22, 36, 36
    f = Figure(0, 0, "The parts that each vector register is made of")
    at: dict[str, tuple[float, float]] = {}
    x = float(LEFT + gutter)
    for name, _, parts, wide in blocks:
        f.text(x + len(parts) * wide / 2, 22, name, "t w", "middle")
        for p in parts:
            at[p] = (x, wide)
            x += wide
        x += gap
    f.width = x - gap + LEFT
    f.text(LEFT + gutter - 5, 22, "bits", "t s q", "end")
    y = 30.0
    for k, row in enumerate(rows):
        if k > 1:
            f.text(LEFT + gutter - 5, y + 15, str(regs[row[0]]["bits"]), "s q", "end")
        for r in row:
            mine = leaves(r)
            if k < 2 and any(parts[0] in mine for _, _, parts, _ in blocks):  # the first of its block, which has a width of its own
                f.text(min(at[p][0] for p in mine) - 5, y + 15, str(regs[r]["bits"]), "s q", "end")
            for _, colour, parts, wide in blocks:
                held = [p for p in parts if p in mine]
                if held:
                    f.cell(at[held[0]][0], y, wide * len(held), high, r, colour, "s" if wide * len(held) < 41 else "")
                    if held[0] != parts[0]:
                        divide(f, at[held[0]][0], y, high)
        y += high + (10 if k in (1, 2, 4, 6) else 4)
    f.height = y - 4 + LEFT
    return f


def accumulator_registers() -> Figure:
    """dm0, its halves and quarters, and the lanes of 32 and 64 bits in them."""
    regs = load("registers")
    lane, high = 11.4, 22
    wide = 64 * lane
    f = Figure(2 * LEFT + wide, 0, "The parts of accumulator dm0 and the lanes that lie in each")
    y = 26.0
    for bit in range(0, 2049, 512):
        f.text(LEFT + bit / 32 * lane, 18, str(bit) if bit else "bit 0", "s q", "start" if bit == 0 else "end" if bit == 2048 else "middle")
    level = ["dm0"]
    while level:
        for k, r in enumerate(level):
            w, quarter = regs[r]["bits"] / 32 * lane, len(level) == 4
            f.cell(LEFT + k * w, y, w, high, r, "d" if quarter else "none", opacity=1 - 0.22 * k if quarter else None)
        level = [p for r in level for p in regs[r].get("parts", [])]
        y += high + 4
    for bits in (32, 64):
        f.text(LEFT, y + 14, f"lanes of {bits} bits", "t s q")
        y += 19 if bits == 64 else 31
        n = 2048 // bits
        for k in range(n):
            f.cell(LEFT + k * wide / n, y, wide / n, 18, str(k) if bits == 64 else "", "d", "s", 1 - 0.22 * (k * 4 // n))
            if bits == 32 and (k % 4 == 0 or k == n - 1):  # two digits are as wide as the lane
                f.text(LEFT + (k + 0.5) * wide / n, y - 4, str(k), "s", "middle")
        y += 18 + 4
    f.height = y - 4 + LEFT
    return f


def block_bytes() -> Figure:
    """Both formats: the packed bytes in memory between the exponents and the mantissas of the ex register, block above block."""
    byte, gutter, high = 9.3, 62, 22
    f = Figure(2 * LEFT + gutter + 72 * byte, 0, "The bytes of 64 elements of bfp16ebs8 and bfp16ebs16 in memory and in an ex register")
    y = 12.0
    for size in (8, 16):
        blocks, whole = 64 // size, (size + 1) * byte
        f.text(LEFT, y + 10, f"bfp16ebs{size}", "w")
        f.text(LEFT + gutter + 40, y + 10, f"{blocks} blocks of {size + 1} bytes", "t s q")
        y += 20
        rows = {"e": y, "memory": y + high + 26, "x": y + 2 * high + 52}
        for (name, top), count in zip(rows.items(), (8, 64 + blocks, 64), strict=True):
            f.text(LEFT, top + 9, name, "" if len(name) == 1 else "t")
            f.text(LEFT, top + 20, f"{count} bytes", "t s q")
        for b in range(blocks):
            x = LEFT + gutter + b * whole
            copies = size // 8
            for c in range(copies):
                f.cell(x + c * whole / copies, rows["e"], whole / copies, high, f"E{b}", "b")
                if b or c:
                    divide(f, x + c * whole / copies, rows["e"], high)
            f.path(f"M{x + byte / 2:.1f} {rows['memory']}V{rows['e'] + high}", "lq")
            if copies == 2:
                f.path(f"M{x + byte / 2:.1f} {rows['memory'] - 13}H{x + whole / 2 + byte / 2:.1f}V{rows['e'] + high}", "lq")
            f.rect(x, rows["memory"], byte, high, "b")
            f.cell(x + byte, rows["memory"], size * byte, high, f"m{b * size}-{b * size + size - 1}", "a")
            f.text(x, rows["memory"] + high + 11, str(b * (size + 1)), "s q")
            f.cell(x, rows["x"], whole, high, f"m{b * size}-{b * size + size - 1}", "a")
            if b:
                divide(f, x, rows["x"], high)
        f.text(LEFT, rows["memory"] + high + 11, "at byte", "t s q")
        y = rows["x"] + high + 24
    f.height = y - 24 + LEFT
    return f


def walk(outer: bool) -> Figure:
    """The registers of a walk, the elements of memory in the order in which it reaches them, and pointer and counters at each access."""
    regs = load("registers")
    # elements of 64 bytes; the 3D walk's memory rows have room for the block that would come next
    unit, per_row = 64, 12 if outer else 8
    value = {"dn0": 3, "dj0": unit, "m0": -11 * unit, "dn4": 1, "dj4": 9 * unit} if outer else {"dn0": 3, "dj0": unit, "m0": 5 * unit}
    colour = {"dj0": "f", "dj4": "g", "m0": "e"}
    counters = ["dc0", "dc4"] if outer else ["dc0"]
    count = 16 if outer else 12
    steps: list[tuple[int, dict[str, int], str]] = []  # per access: pointer, counters, register that is added after it
    p, dc = 0, dict.fromkeys(counters, 0)
    for _ in range(count):
        for c in counters:
            if dc[c] < value["dn" + c[2:]]:
                add, after = "dj" + c[2:], {**{k: 0 for k in counters[:counters.index(c)]}, c: dc[c] + 1}
                break
        else:
            add, after = "m0", dict.fromkeys(counters, 0)
        steps.append((p, dict(dc), add))
        p, dc = (p + value[add]) & MASK20, {**dc, **after}

    gutter, wide, high = 62, 41 if outer else 42, 22
    f = Figure(2 * LEFT + gutter + count * wide, 0, f"A {3 if outer else 2}D walk over elements of 64 bytes")
    y = 14.0
    for name in (regs["d0_3d"]["parts"] if outer else ["d0"]):
        f.text(LEFT, y + 15, name, "w")
        for k, r in enumerate(regs[name]["parts"]):
            text = f"{r} = {value[r]}" if r in value else f"{r} = 0" if r in counters else f"{r} unused"
            f.cell(LEFT + gutter + k * count * wide / 4, y, count * wide / 4, high, text, colour.get(r, "none"))
        y += high + 4
    y += 24
    # memory
    order = {q: k for k, (q, _, _) in enumerate(steps)}
    rows = max(order) // unit // per_row + 1
    cell, between = count * wide / per_row, 30
    left = LEFT + gutter
    f.text(LEFT, y - 6, "address", "t s q")
    for k in range(per_row):
        f.text(left + (k + 0.5) * cell, y - 6, f"+{k * unit}", "s q", "middle")
    corner: dict[int, tuple[float, float]] = {}
    for r in range(rows):
        top = y + r * (high + between)
        f.text(LEFT, top + 15, f"+{r * per_row * unit}", "s q")
        for k in range(per_row):
            address = (r * per_row + k) * unit
            n = order.get(address)
            corner[address] = (left + (k + 0.5) * cell, top)
            f.cell(left + k * cell, top, cell, high, "" if n is None else str(n), "none" if n is None else colour[steps[n][2]])
    for (a, _, add), (b, _, _) in pairwise(steps):
        if add != "dj0":
            (x1, y1), (x2, y2) = corner[a], corner[b]
            if y2 > y1:
                f.elbow(x1, y1 + high, x2 + 0.3 * cell * outer, y2)
                f.text((x1 + x2) / 2, y1 + high + between / 2 - 4, f"+{add}", "s", "middle")
            else:  # beside the arrows that go down
                f.elbow(x1 + 0.3 * cell, y1, x2 - 0.3 * cell, y2 + high)
                f.text(x2 - 0.3 * cell + 7, y2 + high + between / 2 - 4, f"+{add}", "s")
    y += rows * (high + between) - between + 26
    # time
    for label, texts, kinds in (("access", [str(k) for k in range(count)], None), ("p0", [f"+{q}" for q, _, _ in steps], None),
                                *((c, [str(s[1][c]) for s in steps], None) for c in counters), ("p0 +=", [s[2] for s in steps], [colour[s[2]] for s in steps])):
        f.text(LEFT, y + 14, label, "" if label != "access" else "t")
        if label == "access":
            for k, t in enumerate(texts):
                f.text(left + (k + 0.5) * wide, y + 14, t, "", "middle")
        else:
            f.cells(left, y, wide, 20, texts, kinds or "none", "s" if label == "p0" else "")
        y += 20
    f.height = y + LEFT
    return f


def all_figures() -> Iterator[tuple[str, Figure]]:
    yield "registers-vector", vector_registers()
    yield "registers-accumulator", accumulator_registers()
    yield "bfp16-bytes", block_bytes()
    yield "walk-2d", walk(outer=False)
    yield "walk-3d", walk(outer=True)
