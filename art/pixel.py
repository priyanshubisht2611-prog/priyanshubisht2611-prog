"""Tiny pixel-art toolkit that writes crisp, animated SVGs for a GitHub README.

Coordinates are in art-grid pixels; the SVG viewBox uses the same units and the
image is scaled up with shape-rendering="crispEdges".

    c = Canvas(160, 100)
    c.rect(0, 0, 160, 100, SKY)                         # background
    c.sprite(BOAT, {"o": ORANGE, "w": WHITE}, 40, 50)   # ASCII sprite
    with c.group("bob"):                                # animated layer (CSS class)
        c.sprite(...)
    svg = c.svg("Title", "Description", css=".bob{animation:...}")

Sprites are lists of strings; "." or " " is transparent, any other character is
looked up in the palette. Each layer is a pixel grid where later drawing
overwrites earlier drawing (true pixel-art paint order). On output, same-colour
runs in a row are merged and grouped into one <path> per colour.
"""
from contextlib import contextmanager

REDUCED = "@media (prefers-reduced-motion: reduce){[class]{animation:none!important}}"


class Canvas:
    """A tree of layers. Static drawing goes into the current node's latest static
    layer; `with c.group(cls):` opens an animated child (an SVG <g class>) drawn
    above everything before it. Groups nest: a group opened inside another group
    becomes its child, so the parent's animation moves it too. Static drawing after
    a group goes into a new layer above that group."""

    def __init__(self, w, h):
        self.w, self.h = w, h
        self.root = {"cls": None, "style": None, "layers": []}
        self.layers = self.root["layers"]          # kept for compatibility
        self._cur = [self.root]

    def _static(self):
        node = self._cur[-1]
        if not node["layers"] or "px" not in node["layers"][-1]:
            node["layers"].append({"px": {}})
        return node["layers"][-1]["px"]

    # ---- drawing -------------------------------------------------------
    def rect(self, x, y, w, h, color):
        layer = self._static()
        for yy in range(int(y), int(y + h)):
            if 0 <= yy < self.h:
                for xx in range(int(x), int(x + w)):
                    if 0 <= xx < self.w:
                        layer[(xx, yy)] = color

    def px(self, x, y, color):
        self.rect(x, y, 1, 1, color)

    def sprite(self, rows, palette, x, y, flip=False):
        for j, row in enumerate(rows):
            row = row[::-1] if flip else row
            for i, ch in enumerate(row):
                if ch not in ". ":
                    self.rect(x + i, y + j, 1, 1, palette[ch])

    def text(self, s, x, y, color, scale=1, gap=1):
        """Draw text in the built-in 5x7 pixel font. Returns the width drawn."""
        cx = x
        for ch in s.upper():
            glyph = FONT.get(ch)
            if glyph is None:
                cx += (3 + gap) * scale
                continue
            for j, row in enumerate(glyph):
                for i, bit in enumerate(row):
                    if bit == "#":
                        self.rect(cx + i * scale, y + j * scale, scale, scale, color)
            cx += (len(glyph[0]) + gap) * scale
        return cx - x - gap * scale

    @staticmethod
    def text_width(s, scale=1, gap=1):
        return sum(((len(FONT[c][0]) if c in FONT else 3) + gap) * scale for c in s.upper()) - gap * scale

    @contextmanager
    def group(self, cls, style=None):
        node = {"cls": cls, "style": style, "layers": []}
        self._cur[-1]["layers"].append(node)
        self._cur.append(node)
        try:
            yield
        finally:
            self._cur.pop()

    def _flat(self, node=None):
        node = node or self.root
        for layer in node["layers"]:
            if "px" in layer:
                yield layer["px"]
            else:
                yield from self._flat(layer)

    def ascii(self, step=1):
        """Composite every layer (animations at rest) and return a text preview:
        one character per pixel (or per `step` pixels), with a legend of colours."""
        grid = {}
        for px in self._flat():
            grid.update(px)
        chars = "#@%&*+=-:;~o0OxXsSwWmMnNcCvVzZaAbBdDeEfFgGhHkKqQrRtTuUyY123456789"
        legend = {}
        lines = []
        for y in range(0, self.h, step):
            row = []
            for x in range(0, self.w, step):
                c = grid.get((x, y))
                if c is None:
                    row.append(" ")
                    continue
                if c not in legend:
                    legend[c] = chars[len(legend) % len(chars)]
                row.append(legend[c])
            lines.append("".join(row))
        key = "  ".join(f"{v}={k}" for k, v in legend.items())
        return "\n".join(lines) + "\nlegend: " + key

    # ---- output --------------------------------------------------------
    @staticmethod
    def _emit_layer(px):
        by_color, rows = {}, {}
        for (x, y), c in px.items():
            rows.setdefault(y, {})[x] = c
        for y in sorted(rows):
            row = rows[y]
            xs = sorted(row)
            i = 0
            while i < len(xs):
                x0, c = xs[i], row[xs[i]]
                k = i
                while k + 1 < len(xs) and xs[k + 1] == xs[k] + 1 and row[xs[k + 1]] == c:
                    k += 1
                w = xs[k] - x0 + 1
                by_color.setdefault(c, []).append(f"M{x0} {y}h{w}v1h-{w}z")
                i = k + 1
        return "".join(f'<path fill="{c}" d="{"".join(d)}"/>' for c, d in by_color.items())

    def _emit_node(self, node):
        parts = []
        for layer in node["layers"]:
            if "px" in layer:
                if layer["px"]:
                    parts.append(self._emit_layer(layer["px"]))
            else:
                body = self._emit_node(layer)
                st = f' style="{layer["style"]}"' if layer["style"] else ""
                parts.append(f'<g class="{layer["cls"]}"{st}>{body}</g>')
        return "".join(parts)

    def svg(self, title, desc, css="", scale=4):
        parts = [self._emit_node(self.root)]
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" '
                f'width="{self.w * scale}" height="{self.h * scale}" shape-rendering="crispEdges" '
                f'role="img" aria-labelledby="t d">\n'
                f'<title id="t">{title}</title><desc id="d">{desc}</desc>\n'
                f'<style>{css}{REDUCED}</style>\n{"".join(parts)}\n</svg>\n')


def write(path, svg):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)


# 5x7 pixel font (uppercase, digits, a few symbols); narrow glyphs are allowed.
FONT = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".###.", "#...#", "#....", "#....", "#....", "#...#", ".###."],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".###.", "#...#", "#....", "#.###", "#...#", "#...#", ".####"],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": ["###", ".#.", ".#.", ".#.", ".#.", ".#.", "###"],
    "J": ["..###", "...#.", "...#.", "...#.", "#..#.", "#..#.", ".##.."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "Q": [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    "X": ["#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "Z": ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    "0": [".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."],
    "1": [".#.", "##.", ".#.", ".#.", ".#.", ".#.", "###"],
    "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    "3": ["####.", "....#", "....#", ".###.", "....#", "....#", "####."],
    "4": ["#..#.", "#..#.", "#..#.", "#####", "...#.", "...#.", "...#."],
    "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    "6": [".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."],
    "7": ["#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."],
    "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    "9": [".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."],
    "-": ["...", "...", "...", "###", "...", "...", "..."],
    ".": [".", ".", ".", ".", ".", ".", "#"],
    ":": [".", ".", "#", ".", "#", ".", "."],
    "/": ["....#", "...#.", "...#.", "..#..", ".#...", ".#...", "#...."],
    ">": ["#..", ".#.", "..#", "..#", "..#", ".#.", "#.."],
    "_": ["....", "....", "....", "....", "....", "....", "####"],
    "!": ["#", "#", "#", "#", "#", ".", "#"],
    "?": [".###.", "#...#", "....#", "..##.", "..#..", ".....", "..#.."],
    "@": [".###.", "#...#", "#.###", "#.#.#", "#.###", "#....", ".####"],
}
