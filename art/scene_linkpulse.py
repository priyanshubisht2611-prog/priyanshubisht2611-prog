"""LinkPulse: a phishing pun under water.

A baited hook (chain-link = a URL, plus an '@' tag) dangles in a calm lake.
A round fish swims toward it, a shield with '!' pops up, a risk meter fills
green -> yellow -> red, and the fish turns and swims away safely.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pixel  # noqa: E402
from palette import (INK, NIGHT, DEEP, BLUE, SKY, SKY_LIGHT, MIST, WHITE,  # noqa: E402
                     SNOW, STONE_DARK, STONE, PINE_DARK, PINE, LEAF, LEAF_LIGHT,
                     SUN, ORANGE, CORAL, RED, BROWN_DARK, BROWN, SAND, PINK)

W, H = 160, 96
SCENE_H = 84
c = pixel.Canvas(W, H)

N4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


def blit(pixels, ox, oy, outline=INK):
    """Draw a {(x, y): colour} shape at (ox, oy) with a 1px 4-neighbour outline."""
    if outline:
        ring = {(x + dx, y + dy) for (x, y) in pixels for dx, dy in N4} - set(pixels)
        for x, y in ring:
            c.px(ox + x, oy + y, outline)
    for (x, y), col in pixels.items():
        c.px(ox + x, oy + y, col)


# ---------------------------------------------------------------- background
def water_color(x, y):
    """Banded lake colour with stepped, slightly wavy band edges."""
    wob = 1 if (x // 7) % 2 else 0
    yy = y + wob
    if yy < 22:
        return SKY_LIGHT
    if yy < 40:
        return SKY
    if yy < 60:
        return BLUE
    return DEEP


LIGHTER = {SKY_LIGHT: MIST, SKY: SKY_LIGHT, BLUE: SKY, DEEP: BLUE}
RAYS = (6, 30, 58, 96, 126)       # x where each light ray meets the surface


def in_ray(x, y):
    for i, xs in enumerate(RAYS):
        cx = xs + (y - 9) * 0.55
        wdt = 3 if i % 2 else 4
        if cx <= x < cx + wdt:
            return True
    return False


for y in range(9, 76):
    for x in range(W):
        col = water_color(x, y)
        if in_ray(x, y):
            if y < 40 or (y < 58 and (x + y) % 2 == 0):
                col = LIGHTER[col]
        c.px(x, y, col)

# sky, distant shore, sun
c.rect(0, 0, W, 9, MIST)
for x in range(W):                       # rolling far hills
    h = 2 + (1 if (x // 9) % 3 == 0 else 0) + (1 if (x // 23) % 2 == 0 else 0)
    c.rect(x, 7 - h, 1, h, PINE if (x // 23) % 2 else LEAF)
for tx in (6, 15, 27, 40):                 # a few pines on the far shore
    for j, half in enumerate((0, 1, 1, 2)):
        c.rect(tx - half, 1 + j, 2 * half + 1, 1, PINE_DARK)
    c.px(tx, 5, BROWN_DARK)
SUN_PX = {(x, y): (WHITE if (x - 1) ** 2 + (y - 1) ** 2 < 3 else SUN)
          for x in range(-6, 7) for y in range(-6, 7) if x * x + y * y <= 30}
for (x, y), col in SUN_PX.items():
    c.px(148 + x, 2 + y, col)
# water surface: bright ripple line
for x in range(W):
    c.px(x, 7, WHITE if (x // 3) % 4 == 0 else SKY_LIGHT)
    c.px(x, 8, MIST if (x // 4) % 3 else WHITE)

# sandy bottom with pebbles
for x in range(W):
    top = 76 - (1 if (x // 11) % 3 == 1 else 0) - (1 if 60 < x < 100 else 0)
    c.rect(x, top, 1, SCENE_H - top, SAND)
    c.px(x, top, ORANGE)
for x, y in ((14, 80), (37, 82), (63, 79), (89, 81), (117, 80), (146, 82), (25, 78), (104, 78)):
    c.px(x, y, BROWN)
    c.px(x + 1, y, BROWN_DARK)
for rx, ry, w in ((44, 74, 7), (98, 73, 9)):
    rock = {}
    for i in range(w):
        for j in range(4):
            if (i == 0 or i == w - 1) and j == 0:
                continue
            rock[(i, j)] = STONE if j < 2 and i < w - 2 else STONE_DARK
    blit(rock, rx, ry)


def seaweed(x0, base, height, phase, dark=PINE, light=LEAF):
    for j in range(height):
        y = base - j
        off = [0, 1, 1, 0, -1, -1][(j // 2 + phase) % 6]
        c.px(x0 + off - 1, y, INK)
        c.px(x0 + off, y, dark)
        c.px(x0 + off + 1, y, light)
        c.px(x0 + off + 2, y, INK)
    c.px(x0 + [0, 1, 1, 0, -1, -1][((height - 1) // 2 + phase) % 6], base - height, INK)
    c.px(x0 + 1 + [0, 1, 1, 0, -1, -1][((height - 1) // 2 + phase) % 6], base - height, INK)


for x0, hgt, ph, dk, lt in ((3, 15, 0, PINE, LEAF), (9, 10, 3, PINE_DARK, PINE),
                            (134, 22, 1, PINE, LEAF), (141, 31, 4, PINE, LEAF_LIGHT),
                            (149, 19, 2, PINE_DARK, PINE), (155, 25, 5, PINE, LEAF)):
    seaweed(x0, 76, hgt, ph, dk, lt)

# pink branching coral and a starfish to break up the deep band
CORAL_BRANCH = ["p...p...p",
                "p...p..pp",
                "pp.pq..p.",
                ".p.pq.pp.",
                ".pppqpp..",
                "...pqq...",
                "...pq....",
                "...qq...."]
cp = {}
for j, row in enumerate(CORAL_BRANCH):
    for i, ch in enumerate(row):
        if ch != ".":
            cp[(i, j)] = PINK if ch == "p" else CORAL
blit(cp, 72, 67)
STAR = ["..s..", ".sos.", "sssss", ".s.s."]
blit({(i, j): (ORANGE if ch == "o" else SUN) for j, row in enumerate(STAR)
      for i, ch in enumerate(row) if ch != "."}, 24, 72)

# ---------------------------------------------------------------- sprites
def fish():
    """Round friendly fish facing right, 30 x 19 (local coords)."""
    P = {}
    cx, cy, rx, ry = 18.5, 10, 10.6, 7.6
    for y in range(19):
        for x in range(8, 30):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d <= 1:
                if y >= cy + 3:
                    col = SUN
                elif ((x - cx) / rx) ** 2 + ((y - 1.2 - cy) / ry) ** 2 > 1:
                    col = CORAL                      # darker back
                else:
                    col = ORANGE
                P[(x, y)] = col
    for x in range(0, 10):                           # forked tail
        half = 1.5 + (9 - x) * 0.42
        for y in range(19):
            if abs(y - cy) <= half and not (x < 3 and abs(y - cy) < 2):
                P.setdefault((x, y), ORANGE if abs(y - cy) < half - 1.2 and x > 1 else CORAL)
    for x, y in ((15, 1), (16, 1), (17, 1), (16, 0), (17, 0), (18, 1), (14, 2)):  # dorsal fin
        P[(x, y)] = CORAL
    for y in range(4, 16):                           # gill stripe
        if (14, y) in P and P[(14, y)] != SUN:
            P[(14, y)] = CORAL
    EYE = ["..www..",
           ".wwwKK.",
           "wwwwKKw",
           "wwwwKKw",
           ".wwwww.",
           "..www.."]
    for j, row in enumerate(EYE):
        for i, ch in enumerate(row):
            if ch != ".":
                P[(20 + i, 5 + j)] = WHITE if ch == "w" else INK
    for x, y in ((28, 12), (27, 13)):               # smile
        P[(x, y)] = INK
    for x, y in ((17, 12), (18, 12), (18, 13), (19, 13), (19, 14)):  # side fin
        P[(x, y)] = CORAL
    return P


def shield():
    """Shield with a red '!', 17 x 20."""
    P = {}
    for y in range(20):
        half = 8 if y < 11 else 8 - (y - 10) * 0.9
        for x in range(17):
            if abs(x - 8) <= half + 0.01:
                if y == 0 and abs(x - 8) == 8:
                    continue
                P[(x, y)] = WHITE if x <= 8 else MIST
    for (x, y) in list(P):                           # soft right/bottom bevel
        if (x + 1, y) not in P or (x, y + 1) not in P:
            if x > 8 or y > 14:
                P[(x, y)] = SKY_LIGHT
    for y in range(3, 11):
        for x in (7, 8, 9):
            P[(x, y)] = RED
    for x in (7, 8, 9):
        P[(x, 13)] = RED
        P[(x, 14)] = RED
    return P


def draw_link(ox, oy, rw=14, rh=9, dx=9, dy=4):
    """Two interlocked links (the URL 'link' icon) drawn at (ox, oy).
    Ring B sits lower-right of ring A so they cross like the familiar icon."""
    def ring():
        pts = set()
        for y in range(rh):
            for x in range(rw):
                if x in (0, rw - 1) and y in (0, rh - 1):
                    continue
                if 2 <= x <= rw - 3 and 2 <= y <= rh - 3:
                    continue
                pts.add((x, y))
        return pts
    ra = {(x, y): (SUN if y < rh // 2 else ORANGE) for (x, y) in ring()}
    rb = {(x + dx, y + dy): (SNOW if y < rh // 2 else STONE) for (x, y) in ring()}
    blit(ra, ox, oy)
    blit(rb, ox, oy)                       # B over A on the lower-left crossing
    for y in range(dy - 1, dy + 3):        # A over B on the upper-right crossing
        for x in (rw - 2, rw - 1):
            c.px(ox + x, oy + y, ra[(x, y)])
    for y in (dy, dy + 1):
        c.px(ox + rw - 3, oy + y, INK)
        c.px(ox + rw, oy + y, INK)


# ---------------------------------------------------------------- composition
FISH_X, FISH_Y = 14, 40
SH_X, SH_Y = 66, 32
MT_X, MT_Y = 87, 32          # meter frame top-left (frame 6 x 23)
MT_IN_X, MT_IN_Y, MT_IN_W, MT_IN_H = MT_X + 1, MT_Y + 1, 4, 20
LINE_X = 114

# snapshot of the background behind the meter's parking slot (see 'fill' below)
bg = dict(c.layers[0]["px"])

# -- a distant school of small fish, one shade darker than the water
FAR = [".##.#", "#####", ".##.#"]
for fx, fy in ((20, 25), (28, 22), (33, 28)):
    c.sprite(FAR, {"#": BLUE}, fx, fy)

# -- bubbles (two staggered columns share one keyframe set)
BUB = [".W.", "W.M", ".M."]
with c.group("rise"):
    for x, y in ((5, 50), (138, 46), (145, 60)):
        c.sprite(BUB, {"W": WHITE, "M": MIST}, x, y)
    for x, y in ((9, 58), (151, 40)):
        c.px(x, y, WHITE)
with c.group("rise r2"):
    for x, y in ((2, 56), (142, 54), (152, 66)):
        c.sprite(BUB, {"W": WHITE, "M": MIST}, x, y)
    for x, y in ((139, 64), (8, 44)):
        c.px(x, y, WHITE)

# -- hook, line, bobber and bait bob together
with c.group("bob"):
    c.rect(LINE_X, 0, 1, 3, STONE_DARK)
    bob = {}
    for y in range(8):
        for x in range(5):
            if (y in (0, 7) and x in (0, 4)):
                continue
            bob[(x, y)] = RED if y < 4 else WHITE
    bob[(1, 1)] = WHITE
    blit(bob, LINE_X - 2, 4)
    c.rect(LINE_X, 13, 1, 31, STONE_DARK)
    # '@' tag tied to the line
    c.rect(LINE_X + 1, 22, 2, 1, STONE_DARK)
    tag = {(x, y): WHITE for x in range(9) for y in range(11)}
    blit(tag, LINE_X + 3, 19)
    c.text("@", LINE_X + 5, 21, BLUE)
    # hook: 2px metal (SNOW lit side, STONE shade), barbed point on the left
    hook = ["..........sS",
            "..........sS",
            "..........sS",
            "..........sS",
            ".s........sS",
            "sSs.......sS",
            ".sS.......sS",
            ".sS.......sS",
            ".sS......sS.",
            "..sS....sS..",
            "...sSSSSS..."]
    hp = {}
    for j, row in enumerate(hook):
        for i, ch in enumerate(row):
            if ch != ".":
                hp[(i, j)] = SNOW if ch == "s" else STONE
    # bait: the chain link hangs on the hook bend (hook drawn over its top bar)
    draw_link(LINE_X - 11, 54)
    blit(hp, LINE_X - 10, 44)

# -- the fish swims in, turns at the shield, swims away
with c.group("swim"):
    blit(fish(), FISH_X, FISH_Y)

# -- warning shield and risk meter pop up
with c.group("warn"):
    blit(shield(), SH_X, SH_Y)
    frame = {}
    for y in range(MT_IN_H):
        for x in range(MT_IN_W):
            seg = (MT_IN_H - 1 - y) // 5
            frame[(x, y)] = [LEAF_LIGHT, SUN, ORANGE, RED][seg]
            if x == MT_IN_W - 1:
                frame[(x, y)] = [LEAF, ORANGE, CORAL, RED][seg]
    blit(frame, MT_IN_X, MT_IN_Y)
    for k in range(1, 4):                     # tick marks between segments
        c.px(MT_X + 5, MT_IN_Y + MT_IN_H - 5 * k, INK)

# -- 'fill': an INK cover parks just above the meter (hidden by the redraw
#    below) and steps down/up over the gauge so it fills bottom-up.
PARK_Y = MT_IN_Y - 1 - MT_IN_H                # rows PARK_Y .. MT_IN_Y-2
with c.group("fill"):
    c.rect(MT_IN_X, PARK_Y, MT_IN_W, MT_IN_H, INK)
for y in range(PARK_Y, MT_IN_Y - 1):
    for x in range(MT_IN_X, MT_IN_X + MT_IN_W):
        c.px(x, y, bg[(x, y)])

# ---------------------------------------------------------------- label bar
c.rect(0, SCENE_H, W, H - SCENE_H, NIGHT)
name = "LINKPULSE"
c.text(name, (W - pixel.Canvas.text_width(name)) // 2, 86, WHITE)

# ---------------------------------------------------------------- animation
FW = 30                                          # fish width
FLIP = 2 * FISH_X + FW                           # mirror in place: x -> FLIP - x
APPROACH = 18
DROP = MT_IN_H + 1                               # cover offset that empties the gauge


def tf(dx, flip=False):
    if flip:
        return f"translate({FLIP + dx}px,0) scale(-1,1)"
    return f"translate({dx}px,0)"


css = (
    # hook bob, 3 s
    ".bob{animation:bob 3s steps(1,end) infinite}"
    "@keyframes bob{0%{transform:translate(0,0)}25%{transform:translate(0,-1px)}"
    "50%{transform:translate(0,-2px)}75%{transform:translate(0,-1px)}}"
    # fish: approach, pause, flip, retreat (6 s)
    ".swim{animation:swim 6s infinite}"
    "@keyframes swim{"
    f"0%{{transform:{tf(0)};animation-timing-function:steps({APPROACH // 2},end)}}"
    f"30%{{transform:{tf(APPROACH)};animation-timing-function:steps(1,end)}}"
    f"36%{{transform:{tf(APPROACH - 2)};animation-timing-function:steps(1,end)}}"
    f"42%{{transform:{tf(APPROACH - 2, True)};animation-timing-function:steps({APPROACH - 2 + 3},end)}}"
    f"84%{{transform:{tf(-3, True)};animation-timing-function:steps(3,end)}}"
    f"92%{{transform:{tf(0, True)};animation-timing-function:steps(1,end)}}"
    f"100%{{transform:{tf(0, True)}}}}}"
    # shield + meter frame visible from 30 % to 90 %
    ".warn{animation:warn 6s steps(1,end) infinite}"
    "@keyframes warn{0%{opacity:0}30%{opacity:1}90%{opacity:0}100%{opacity:0}}"
    # gauge cover: hidden (parked) -> empty -> fills in 4 steps
    ".fill{animation:fill 6s steps(1,end) infinite}"
    "@keyframes fill{0%{transform:translate(0,0)}"
    f"30%{{transform:translate(0,{DROP}px)}}"
    f"36%{{transform:translate(0,{DROP - 5}px)}}"
    f"42%{{transform:translate(0,{DROP - 10}px)}}"
    f"48%{{transform:translate(0,{DROP - 15}px)}}"
    "54%{transform:translate(0,0)}}"
    # bubbles rise and pop, 4 s, second column offset by half a cycle
    ".rise{animation:rise 4s steps(10,end) infinite}"
    ".r2{animation-delay:-2s}"
    "@keyframes rise{0%{transform:translate(0,0);opacity:1}"
    "80%{transform:translate(0,-20px);opacity:1}81%{opacity:0}100%{transform:translate(0,-20px);opacity:0}}"
)

if __name__ == "__main__":
    out_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "pixel")
    os.makedirs(out_dir, exist_ok=True)
    svg = c.svg("LinkPulse",
                "Pixel-art lake: a fish swims toward a hook baited with a chain link and an @ tag; "
                "a warning shield pops up, a risk meter fills from green to red, and the fish swims away.",
                css=css, scale=4)
    path = os.path.join(out_dir, "linkpulse.svg")
    pixel.write(path, svg)
    print(c.ascii())
    print(os.path.normpath(path), len(svg.encode("utf-8")), "bytes")
