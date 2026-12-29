"""Drawing: rows of cells, arrows and labels in one style, light and dark.

A figure is an SVG file of its own that a page shows as an image. All figures have the same style block: colours are custom properties
of the class "fig", so that the site, which puts the drawing into the page, can set them for the reader's choice of light or dark."""

from __future__ import annotations

from dataclasses import dataclass, field
from html import escape

# name: (light, dark). The letters are fills that carry a meaning in one figure; the text on them is always --ink.
COLOURS = {
    "paper": ("#ffffff", "#15181c"), "ink": ("#1c2127", "#e6e9ed"), "soft": ("#5c6670", "#a2abb5"), "line": ("#aeb6bf", "#5a646f"), "none": ("#f1f3f5", "#23282e"),
    "a": ("#a9cdf5", "#2c69a8"), "b": ("#f8c98b", "#935715"), "c": ("#a8ddb0", "#236b36"), "d": ("#dcbdf0", "#69418a"), "e": ("#f5b1b1", "#8d3636"), "f": ("#9fdcdc", "#1c6869"),
    "g": ("#e6dc8e", "#6c6115"), "h": ("#cfd4da", "#39424b")}

STYLE = (".fig{" + "".join(f"--{k}:{v[0]};" for k, v in COLOURS.items()) + "}"
         "@media (prefers-color-scheme:dark){.fig{" + "".join(f"--{k}:{v[1]};" for k, v in COLOURS.items()) + "}}"
         ".fig text{fill:var(--ink);font:12px ui-monospace,'SF Mono',Menlo,Consolas,'DejaVu Sans Mono',monospace}"
         ".fig .t{font-family:system-ui,-apple-system,'Segoe UI',Roboto,'Helvetica Neue',Arial,sans-serif}"
         ".fig .s{font-size:10px}.fig .xs{font-size:8px}.fig .q{fill:var(--soft)}.fig .w{font-weight:600}"
         ".fig .k{stroke:var(--line);stroke-width:1}.fig .l{fill:none;stroke:var(--ink);stroke-width:1.3}.fig .lq{fill:none;stroke:var(--soft);stroke-width:1}"
         ".fig .o{fill:none;stroke:var(--ink);stroke-width:2}.fig .dash{stroke-dasharray:4 3}.fig .m{fill:var(--ink)}.fig .mq{fill:var(--soft)}"
         + "".join(f".fig .{k}{{fill:var(--{k})}}" for k in ("paper", "none", "a", "b", "c", "d", "e", "f", "g", "h")))


def number(x: float) -> str:
    return f"{x:.1f}".rstrip("0").rstrip(".")


@dataclass
class Figure:
    """Shapes at coordinates in pixels. `alt` says what it shows, for those who do not see it."""

    width: float
    height: float
    title: str
    out: list[str] = field(default_factory=list)

    def rect(self, x: float, y: float, w: float, h: float, kind: str = "none", *, line: bool = True, opacity: float | None = None, round: float = 0) -> None:
        self.out.append(f'<rect x="{number(x)}" y="{number(y)}" width="{number(w)}" height="{number(h)}" class="{kind}{" k" if line else ""}"'
                        + (f' fill-opacity="{opacity:.2f}"' if opacity is not None else "") + (f' rx="{number(round)}"' if round else "") + "/>")

    def text(self, x: float, y: float, text: str, kind: str = "", anchor: str = "start") -> None:
        self.out.append(f'<text x="{number(x)}" y="{number(y)}"' + (f' class="{kind}"' if kind else "") + (f' text-anchor="{anchor}"' if anchor != "start" else "") + f">{escape(text)}</text>")

    def cell(self, x: float, y: float, w: float, h: float, text: str = "", kind: str = "none", size: str = "", opacity: float | None = None) -> None:
        """A box with a text in its middle; the text is left out if it does not fit."""
        self.rect(x, y, w, h, kind, opacity=opacity)
        em = {"": 7.3, "s": 6.1, "xs": 4.9}
        for s in (size, "s", "xs"):
            if text and len(text) * em[s] <= w - 1:
                self.text(x + w / 2, y + h / 2 + {"": 4.2, "s": 3.5, "xs": 2.9}[s], text, s, "middle")
                return

    def cells(self, x: float, y: float, w: float, h: float, texts: list[str], kinds: list[str] | str = "none", size: str = "") -> None:
        """A row of boxes of the same width."""
        for k, t in enumerate(texts):
            self.cell(x + k * w, y, w, h, t, kinds if isinstance(kinds, str) else kinds[k], size)

    def path(self, d: str, kind: str = "l", arrow: bool = False) -> None:
        self.out.append(f'<path d="{d}" class="{kind}"' + (f' marker-end="url(#{"arrow-q" if "lq" in kind else "arrow"})"' if arrow else "") + "/>")

    def arrow(self, x1: float, y1: float, x2: float, y2: float, kind: str = "l") -> None:
        self.path(f"M{number(x1)} {number(y1)}L{number(x2)} {number(y2)}", kind, arrow=True)

    def elbow(self, x1: float, y1: float, x2: float, y2: float, kind: str = "l") -> None:
        """Down, across, down: an arrow between two rows."""
        middle = (y1 + y2) / 2
        self.path(f"M{number(x1)} {number(y1)}V{number(middle)}H{number(x2)}V{number(y2)}", kind, arrow=True)

    def line(self, x1: float, y1: float, x2: float, y2: float, kind: str = "lq") -> None:
        self.path(f"M{number(x1)} {number(y1)}L{number(x2)} {number(y2)}", kind)

    def span(self, x1: float, x2: float, y: float, text: str, kind: str = "s q") -> None:
        """A measure with ticks at its ends and a text above its middle."""
        self.path(f"M{number(x1)} {number(y - 3)}V{number(y + 3)}M{number(x2)} {number(y - 3)}V{number(y + 3)}M{number(x1)} {number(y)}H{number(x2)}", "lq")
        self.text((x1 + x2) / 2, y - 5, text, kind, "middle")

    def svg(self) -> str:
        w, h = number(self.width), number(self.height)
        body = "\n".join(self.out)
        markers = "".join(f'<marker id="{i}" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L8 4L0 8z" class="{c}"/></marker>'
                          for i, c in (("arrow", "m"), ("arrow-q", "mq")) if f"url(#{i})" in body)
        return (f'<svg xmlns="http://www.w3.org/2000/svg" class="fig" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(self.title)}">\n'
                f"<style>{STYLE}</style>\n" + (f"<defs>{markers}</defs>\n" if markers else "") + f'<rect width="{w}" height="{h}" class="paper" rx="4"/>\n{body}\n</svg>\n')
