"""Figures of single instruction pages, and of the undocumented size code."""

from __future__ import annotations

import math
import struct
from collections.abc import Callable, Iterator

from figures.svg import Figure

LEFT = 14


# --- helpers ------------------------------------------------------------------------------------------------------------------------------------------


def strip(f: Figure, x: float, y: float, *, unit: float, high: float, runs: list[tuple[int, str, str]]) -> None:
    """A row of runs (bytes, text, colour), one after the other."""
    for count, text, kind in runs:
        f.cell(x, y, count * unit, high, text, kind, "" if len(text) * 7.3 < count * unit - 1 else "s")
        x += count * unit


def outline(f: Figure, x: float, y: float, w: float, h: float) -> None:
    f.path(f"M{x:.1f} {y:.1f}h{w:.1f}v{h:.1f}h{-w:.1f}z", "o")


def bf16(bits: int) -> float:
    """The value of a bf16 bit pattern."""
    return struct.unpack("<f", struct.pack("<I", bits << 16))[0]


class Axes:
    """A plot's frame: values to pixels, ticks with labels at the left and the bottom."""

    def __init__(self, f: Figure, *, x: float, y: float, w: float, h: float, xs: tuple[float, float], ys: tuple[float, float]):
        self.f, self.x, self.y, self.w, self.h, self.xs, self.ys = f, x, y, w, h, xs, ys

    def px(self, v: float) -> float:
        return self.x + (v - self.xs[0]) / (self.xs[1] - self.xs[0]) * self.w

    def py(self, v: float) -> float:
        return self.y + self.h - (v - self.ys[0]) / (self.ys[1] - self.ys[0]) * self.h

    def rows(self, ticks: dict[float, str]) -> None:
        for v, text in ticks.items():
            self.f.path(f"M{self.x:.1f} {self.py(v):.1f}h{self.w:.1f}", "k")
            self.f.text(self.x - 7, self.py(v) + 3.5, text, "s q", "end")

    def columns(self, ticks: dict[float, str]) -> None:
        if any(ticks.values()):
            self.f.text(self.x - 7, self.y + self.h + 14, "x", "s q", "end")
        for v, text in ticks.items():
            self.f.path(f"M{self.px(v):.1f} {self.y:.1f}v{self.h:.1f}", "k")
            self.f.text(self.px(v), self.y + self.h + 14, text, "s q", "middle")

    def curve(self, points: list[tuple[float, float]]) -> str:
        return "M" + "L".join(f"{self.px(a):.1f} {self.py(b):.1f}" for a, b in points)

    def between(self, one: list[tuple[float, float]], other: list[tuple[float, float]], kind: str) -> None:
        """The area between two curves over the same range."""
        self.f.path(self.curve(one) + "L" + self.curve(other[::-1])[1:] + "z", kind)


# --- loads ---------------------------------------------------------------------------------------------------------------------------------------------


def table_lookup() -> Iterator[tuple[str, Figure]]:
    """Four addresses to four places in two lines, and to the result's 8-byte lanes."""
    addresses, unit, gap, high = (0x70008, 0x7000C, 0x74010, 0x74038), 5.2, 28, 24
    wide = 64 * unit
    f = Figure(2 * LEFT + 2 * wide + gap, 0, "vldb.4x16.lo: four addresses, the 8 bytes that each lane reads, and the result")
    middle, box = f.width / 2, 76
    top, lines, result = 34.0, 132.0, 236.0
    f.text(LEFT, top + 16, "vldb.4x16.lo", "w")
    f.text(middle - 2 * box - 10, top + 16, "wl1", "", "end")
    f.text(middle - 2 * box - 10, top + 37, "address bits 5..2", "t s q", "end")
    f.text(middle - 2 * box - 10, result + 16, "wl0", "", "end")
    for side, base in enumerate((0x70000, 0x74000)):
        x = LEFT + side * (wide + gap)
        f.text(x + 14 * unit, lines - 7, f"line 0x{base:05X}", "s")
        for half in range(2):
            f.rect(x + half * wide / 2, lines, wide / 2, high, "none")
    for lane, address in enumerate(addresses):
        kind, index = "abcd"[lane], address >> 2 & 15
        at = 32 * (lane & 1) + 2 * index
        there = min(8, 32 * ((lane & 1) + 1) - at)
        f.text(middle + (lane - 1.5) * box, top - 8, f"lane {lane}", "t s q", "middle")
        f.cell(middle + (lane - 2) * box, top, box, high, f"0x{address:05X}", kind)
        f.text(middle + (lane - 1.5) * box, top + 37, str(index), "s", "middle")
        x = LEFT + (lane >> 1) * (wide + gap) + at * unit
        f.cell(x, lines, there * unit, high, f"{at}-{at + there - 1}" if there == 8 else "", kind, "s")
        centre, outer = x + there * unit / 2, lane in (0, 3)
        turn = top + (52 if outer else 62)
        f.path(f"M{middle + (lane - 1.5) * box:.1f} {top + 42}V{turn}H{centre:.1f}V{lines - 1}", "l", arrow=True)
        low = lines + high + (46 if outer else 34)
        out, part = middle + (lane - 2) * box, there / 8 * box
        f.path(f"M{centre:.1f} {lines + high}V{low}H{out + part / 2:.1f}V{result - 1}", "l", arrow=True)
        label = f"byte {at} = {32 * (lane & 1)} + 2*{index}"
        f.text(centre + (-7 if lane == 3 else 7), lines + high + 15, label, "s q", "end" if lane == 3 else "start")
        f.cell(out, result, part, high, f"{8 * lane}-{8 * lane + there - 1}", kind, "s")
        if there < 8:
            f.cell(out + part, result, box - part, high, "0", "none", "s")
    f.height = result + high + LEFT
    yield "vldb-4x", f


def sliding_window() -> Iterator[tuple[str, Figure]]:
    """Three pops of windows 34 bytes apart; every row has its bytes in the column of their address."""
    base, step, unit, high = 0x70000, 34, 3.0, 20
    left = LEFT + 112
    f = Figure(left + 192 * unit + LEFT, 0, "vldb.popx.512: three overlapping windows, the bytes from lfe and from memory, and lfe after each")
    for k, (kind, text) in enumerate((("a", "from lfe"), ("b", "loaded line"))):
        f.rect(left + 100 * k, 12, 14, 10, kind)
        f.text(left + 100 * k + 20, 21, text, "t s")
    outline(f, left + 214, 12, 14, 10)
    f.text(left + 234, 21, "window, to dst", "t s")
    y = 50.0
    for k in range(3):
        x = left + 64 * k * unit
        f.text(x + (5 if k else 0), y - 6, f"0x{base + 64 * k:05X}", "s q")
        if k:
            f.line(x, y - 14, x, y + 22 + 3 * (2 * high + 32) - 22, "lq dash")
    y += 18
    for k in range(3):
        at = k * step  # the window's address, from the base
        line = -(-at // 64) * 64
        f.text(LEFT, y + 9, "vldb.popx.512", "w s")
        f.text(LEFT, y + 22, f"p0 = 0x{base + at:05X}", "s q")
        x = left + at * unit
        if line > at:
            f.cell(x, y, (line - at) * unit, high, f"{line - at} bytes", "a", "s")
        f.cell(left + line * unit, y, 64 * unit, high, "", "b")
        loaded = at + 64 - line
        if loaded > 16:
            f.text(left + (line + loaded / 2) * unit, y + 13.5, f"{loaded} bytes", "s", "middle")
        else:
            f.text(left + line * unit + 4, y - 5, f"{loaded} bytes", "s")
        outline(f, x, y, 64 * unit, high)
        y += high + 10
        keep = min(64, line + 64 - at - step)
        f.text(LEFT, y + 14, "lfe after", "t")
        f.cell(left + (at + step) * unit, y, keep * unit, high, f"{keep} bytes", "a", "s")
        f.span(x, x + step * unit, y + 14, f"k = {step}")
        y += high + 22
    f.height = y - 22 + LEFT
    yield "vldb-fillx", f


# --- functions -----------------------------------------------------------------------------------------------------------------------------------------


def exp2_result(h: int) -> int:
    """vexp2 of a positive bf16 bit pattern below 128.0."""
    return math.floor(bf16(h) * 128) + 0x3F80


TANH_BASE = (0x3F00, 0x3F11, 0x3F24, 0x3F34, 0x3F47, 0x3F59, 0x3F69, 0x3F70, 0x3F78, 0x3F7C, 0x3F80, 0x3F80)
TANH_SHIFT = (0, 0, 0, 0, 0, 0, 1, 1, 2, 2, 4, 4)


def tanh_result(h: int) -> int:
    """vtanh of a positive bf16 bit pattern."""
    e, i = h >> 7, (h & 0x7F) >> 1
    if not 126 <= e <= 128:
        return h if e < 126 else 0x3F80
    k = (e - 126) * 4 + (i >> 4)
    return TANH_BASE[k] + ((i & 15) >> TANH_SHIFT[k])


def arguments(low: float, high: float) -> list[int]:
    """The bf16 bit patterns of the numbers from `low` to `high`, both positive."""
    return [h for h in range(0x7F80) if low <= bf16(h) <= high]


def exp2_curve() -> Iterator[tuple[str, Figure]]:
    """The straight lines against 2^x, and the relative error."""
    f = Figure(700, 262, "vexp2 against the exact 2^x for x from 0 to 2, and its relative error")
    points = [(bf16(h), bf16(exp2_result(h))) for h in [0, *arguments(1 / 128, 2)] if bf16(h) * 128 % 1 == 0]  # (it drops lower bits)
    exact = [(k / 64, 2 ** (k / 64)) for k in range(129)]
    ticks = {0: "0", 0.5: "0.5", 1: "1", 1.5: "1.5", 2: "2"}
    left = Axes(f, x=44, y=40, w=280, h=190, xs=(0, 2), ys=(1, 4))
    left.between(points, exact, "b")
    left.rows({1: "1", 2: "2", 3: "3", 4: "4"})
    left.columns(ticks)
    f.path(left.curve(exact), "l dash")
    f.path(left.curve(points), "l")
    f.text(left.px(1.42), left.py(3.1), "vexp2", "", "end")
    f.text(left.px(1.6), left.py(2.72), "2^x")
    f.text(left.x, 22, "result", "t s q")
    right = Axes(f, x=404, y=40, w=280, h=190, xs=(0, 2), ys=(0, 7))
    error = [(x, (y / 2**x - 1) * 100) for x, y in points]
    right.between(error, [(0, 0), (2, 0)], "b")
    right.rows({0: "0", 2: "2%", 4: "4%", 6: "6%"})
    right.columns(ticks)
    f.path(right.curve(error), "l")
    f.text(right.x, 22, "relative error at the multiples of 1/128", "t s q")
    peak = max(error, key=lambda p: p[1])
    f.text(right.px(0.5) - 4, right.py(peak[1]) - 7, f"+{peak[1]:.2f}%", "s", "end")
    yield "vexp2", f


def tanh_curve() -> Iterator[tuple[str, Figure]]:
    """The lines against tanh, and the absolute error below, over the same x."""
    f = Figure(700, 392, "vtanh against the exact tanh for x from 0 to 4.5, and its error")
    points = [(bf16(h), bf16(tanh_result(h))) for h in [0, *arguments(1 / 32, 4.5)]]
    exact = [(k / 32, math.tanh(k / 32)) for k in range(145)]
    ticks = {0: "0", 0.5: "0.5", 1: "1", 1.5: "1.5", 2: "2", 2.5: "2.5", 3: "3", 3.5: "3.5", 4: "4", 4.5: "4.5"}
    top = Axes(f, x=58, y=36, w=624, h=180, xs=(0, 4.5), ys=(0, 1.1))
    top.between(points, exact, "b")
    top.rows({0: "0", 0.5: "0.5", 1: "1"})
    top.columns(dict.fromkeys(ticks, ""))
    f.path(top.curve(exact), "l dash")
    f.path(top.curve(points), "l")
    for h, base in enumerate(TANH_BASE):
        x = (1 + h % 4 / 4) * 2.0 ** (h // 4 - 1)
        f.out.append(f'<circle cx="{top.px(x):.1f}" cy="{top.py(bf16(base)):.1f}" r="3" class="m"/>')
    f.text(top.x, 22, "result", "t s q")
    f.out.append(f'<circle cx="{top.x + 454:.1f}" cy="18.5" r="3" class="m"/>')
    f.text(top.x + 463, 22, "start of a quarter of a binade", "t s")
    f.text(top.px(0.47), top.py(0.55), "vtanh", "", "end")
    f.text(top.px(0.6), top.py(0.41), "tanh(x)")
    bottom = Axes(f, x=58, y=250, w=624, h=114, xs=(0, 4.5), ys=(-0.012, 0.042))
    error = [(x, y - math.tanh(x)) for x, y in points]
    bottom.between(error, [(0, 0), (4.5, 0)], "b")
    bottom.rows({-0.01: "-0.01", 0: "0", 0.01: "0.01", 0.02: "0.02", 0.03: "0.03", 0.04: "0.04"})
    bottom.columns(ticks)
    f.path(bottom.curve(error), "lq")
    f.text(bottom.x, 242, "error, vtanh - tanh(x)", "t s q")
    yield "vtanh", f


# --- the multiplier and the adder --------------------------------------------------------------------------------------------------------------------------


def adder() -> Iterator[tuple[str, Figure]]:
    """vmac.f of 2^-22 (1 + 2^-8) and 2.0 x 2.0, a column per power of two; both roundings."""
    high_bit, low_bit, cell, high = 3, -30, 17, 20
    left = LEFT + 128
    f = Figure(left + (high_bit - low_bit + 1) * cell + 24 + LEFT, 0, "The adder on 2^-22 (1 + 2^-8) + 2.0 x 2.0: alignment, first rounding, sum, second rounding")

    def at(weight: int) -> float:
        """The left edge of a weight's column."""
        return left + (high_bit - weight) * cell

    def bits(y: float, *, first: int, last: int, ones: tuple[int, ...], kind: Callable[[int], str]) -> None:
        for w in range(first, last - 1, -1):
            f.rect(at(w), y, cell, high, "paper")
            f.cell(at(w), y, cell, high, str(int(w in ones)), kind(w), "s", None if w in ones else 0.35)

    f.text(LEFT, 25, "weight 2^", "t s q")
    for w in range(high_bit - 1, low_bit - 1, -2):
        f.text(at(w) + cell / 2, 25, str(w), "s q", "middle")
    y = 34.0
    f.text(LEFT, y + 9, "2.0 * 2.0", "s")
    f.text(LEFT, y + 20, "e = 127, the largest", "t s q")
    bits(y, first=3, last=-23, ones=(2,), kind=lambda w: "a")
    y += 34
    f.text(LEFT, y + 9, "acc1 0x34808000", "s")
    f.text(LEFT, y + 20, "e = 105", "t s q")
    bits(y, first=-22, last=low_bit, ones=(-22, -30), kind=lambda w: "b" if w >= -23 else "e")
    f.text(at(low_bit - 1) + 4, y + 13.5, "...", "s q")
    f.text(at(-24) + 6, y + high + 14, "rounded away", "t s")
    y += 34
    f.text(LEFT, y + 14, "acc1 on the grid", "t s")
    bits(y, first=-22, last=-23, ones=(-22,), kind=lambda w: "b")
    y += 40
    f.text(LEFT, y + 14, "sum", "t s")
    bits(y, first=3, last=-23, ones=(2, -22), kind=lambda w: "c" if w >= -21 else "e")
    f.text(at(-24) + 6, y + 14, "tie, to even", "t s")
    y += 34
    f.text(LEFT, y + 9, "result 0x40800000", "s")
    f.text(LEFT, y + 20, "24 bits", "t s q")
    bits(y, first=2, last=-21, ones=(2,), kind=lambda w: "c")
    end = y + high
    f.line(at(-24), 30, at(-24), end + 16, "lq dash")
    f.text(at(-24) + 5, end + 16, "grid 2^-23", "s q")
    f.height = end + 28
    yield "vmac-f-adder", f


def expansion() -> Iterator[tuple[str, Figure]]:
    """Five masks of one group of 4 elements: two present take D0, D1 in order, a lone one by its half."""
    cell, high = 40, 24
    data, mask, result = LEFT, LEFT + 2 * cell + 40, LEFT + 6 * cell + 94
    f = Figure(result + 4 * cell + 118, 0, "A compressed group of two elements and its mask, and the four elements it becomes")
    for x, text in ((data, "data"), (mask, "mask, element 0 first"), (result, "elements of the result")):
        f.text(x, 21, text, "t s q")
    for k in range(4):
        for x in (mask, result):
            f.text(x + (k + 0.5) * cell, 36, str(k), "s q", "middle")
    y = 42.0
    for bits in ("1010", "1100", "0100", "0010", "1110"):
        present = [k for k in range(4) if bits[k] == "1"]
        take = {} if len(present) > 2 else dict(zip(present, (0, 1), strict=True)) if len(present) == 2 else {present[0]: present[0] // 2}
        f.cells(data, y, cell, high, ["D0", "D1"], ["ab"[k] if k in take.values() else "none" for k in range(2)])
        f.cells(mask, y, cell, high, list(bits), ["h" if b == "1" else "none" for b in bits])
        f.arrow(mask + 4 * cell + 10, y + high / 2, result - 10, y + high / 2)
        f.cells(result, y, cell, high, [f"D{take[k]}" if k in take else "0" for k in range(4)], ["ab"[take[k]] if k in take else "none" for k in range(4)])
        if len(present) > 2:
            f.text(result + 4 * cell + 12, y + 15.5, "srSparse_of = 1", "s")
        y += high + 10
    f.height = y - 10 + LEFT
    yield "vmul-expansion", f


def block_product() -> Iterator[tuple[str, Figure]]:
    """The 8 x 8 matrix product of block floating point, with everything that lane 21 reads."""
    row, column, wide, high, gap = 2, 5, 34, 21, 6
    exponent = 40
    x0, y0 = LEFT + 14, 50
    x1, y1 = x0 + exponent + gap + 8 * wide + 30, y0 + 9 * high + gap + 44
    f = Figure(x1 + 8 * wide + LEFT, y1 + 8 * high + LEFT, "The matrix product of vmul.f with conf 0x30C, and the row, the column and the exponents that lane 21 reads")
    f.text(x1, 20, "s2: mantissas Y, exponents ey; block t is column t", "t s q")
    f.text(x0, y1 - 10, "s1: mantissas X, exponents ex; block r is row r", "t s q")
    f.text(x1, y1 - 10, "dst: fp32 lanes 8r + t", "t s q")
    f.text(x0, y0 + 46, "vmul.f, conf 0x30C", "w")
    f.text(x0, y0 + 76, f"dst[{8 * row + column}] = 2^(ex[{row}] + ey[{column}] - 266)")
    f.text(x0 + 72, y0 + 96, f"* (X[{8 * row}] Y[{8 * column}] + ... + X[{8 * row + 7}] Y[{8 * column + 7}])")
    for k in range(8):
        f.text(x1 + (k + 0.5) * wide, y0 - 6, str(k), "s q", "middle")
        f.text(x0 - 6, y1 + (k + 0.5) * high + 3.5, str(k), "s q", "end")
        f.cell(x1 + k * wide, y0, wide, high, f"ey[{k}]", "d" if k == column else "none", "s")
        f.cell(x0, y1 + k * high, exponent, high, f"ex[{k}]", "c" if k == row else "none", "s")
        for s in range(8):
            f.cell(x1 + k * wide, y0 + high + gap + s * high, wide, high, str(8 * k + s), "b" if k == column else "none", "s")
            f.cell(x0 + exponent + gap + s * wide, y1 + k * high, wide, high, str(8 * k + s), "a" if k == row else "none", "s")
            f.cell(x1 + s * wide, y1 + k * high, wide, high, str(8 * k + s), "g" if (k, s) == (row, column) else "none", "s")
    yield "vmac-bfp-matrix", f


# --- bytes that move ------------------------------------------------------------------------------------------------------------------------------------------


def window_shift() -> Iterator[tuple[str, Figure]]:
    """Step 16 and three byte counts; the result stands below the window of the stream."""
    unit, high, step = 5.2, 22, 16
    left = LEFT + 62
    f = Figure(left + 128 * unit + LEFT, 0, "vshift.align with a step of 16 bytes and r30 = 16, 12 and 20")
    y = 26.0
    f.text(left, y - 7, "s1", "w")
    f.text(left + 64 * unit, y - 7, "s2", "w")
    strip(f, left, y, unit=unit, high=high, runs=[(step, "0-15", "none"), (64 - step, "16-63", "a"), (64, "0-63", "b")])
    y += high + 34
    x = left + step * unit
    f.text(LEFT, y - 20, "pre = 3", "s")
    f.span(left, x, y - 15, "step 16", "t s q")
    f.text(x + 6, y - 7, "d", "w")
    for count in (16, 12, 20):
        f.text(LEFT, y + 14.5, f"r30 = {count}", "s")
        old = min(64 - step, 64 - count)
        strip(f, x, y, unit=unit, high=high, runs=[(old, f"s1 {step}-{step + old - 1}", "a"), *([(64 - count - old, "0", "none")] if count < step else []),
                                                   (count, f"s2 0-{count - 1}", "b")])
        y += high + 12
    for edge in (step, step + 64):
        f.line(left + edge * unit, 26 + high, left + edge * unit, y - 12, "lq dash")
    f.height = y - 12 + LEFT
    yield "vshift-align", f


def size_code_3() -> Iterator[tuple[str, Figure]]:
    """vmax_lt.sz3 on one word: which comparison chooses which byte."""
    a, b, cell, high = 0x00050001, 0x00040203, 132, 24
    left = LEFT + 74
    f = Figure(left + 4 * cell + LEFT, 0, "vmax_lt.sz3 on one 32-bit word: the comparison that chooses each byte of the result")
    whole, half = a < b, (a & 0xFFFF) < (b & 0xFFFF)  # (positive numbers: signed or not)
    choose = [False, half, whole, whole]

    def word(y: float, name: str, value: int, kinds: list[str]) -> None:
        f.text(LEFT, y + 16, name)
        f.cells(left, y, cell, high, [f"{value >> 8 * k & 0xFF:02X}" for k in (3, 2, 1, 0)], [kinds[k] for k in (3, 2, 1, 0)])

    f.text(LEFT, 22, "vmax_lt.sz3", "w s")
    for k in range(4):
        f.text(left + (3.5 - k) * cell, 22, f"byte {k}", "t s q", "middle")
    word(28, "a", a, ["a"] * 4)
    word(28 + high, "b", b, ["b"] * 4)
    answer = {False: "no", True: "yes"}
    y = 28 + 2 * high + 24
    f.text(LEFT, y + 3, "a < b", "s")
    f.span(left + 4, left + 4 * cell - 4, y, f"32 bits: {answer[whole]}", "s")
    y += 26
    f.span(left + 2 * cell + 4, left + 4 * cell - 4, y, f"16 bits: {answer[half]}", "s")
    y += 16
    f.text(LEFT, y + 15, "chosen by", "t")
    f.cells(left, y, cell, high, ["32 bits", "32 bits", "16 bits", "always a"], "none", "s")
    word(y + high + 14, "result", sum((b if choose[k] else a) & 0xFF << 8 * k for k in range(4)), ["ab"[c] for c in choose])
    f.height = y + 2 * high + 14 + LEFT
    yield "undocumented-size-code-3", f


def all_figures() -> Iterator[tuple[str, Figure]]:
    yield from table_lookup()
    yield from sliding_window()
    yield from exp2_curve()
    yield from tanh_curve()
    yield from adder()
    yield from expansion()
    yield from block_product()
    yield from window_shift()
    yield from size_code_3()
