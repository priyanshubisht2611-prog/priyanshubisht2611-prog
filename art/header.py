"""Profile header: a Himalayan lake at morning, in pixel art.

Snowy peaks, pine hills, a lake with a little sonar boat sending out pings,
clouds drifting, birds crossing, and the name in a pixel font.
Writes ../assets/pixel/header.svg. Deterministic.
"""
import os
import random

from palette import (BLUE, BROWN, BROWN_DARK, CORAL, DEEP, INK, LEAF, LEAF_LIGHT, MIST, NIGHT,
                     ORANGE, PINE, PINE_DARK, SKY, SKY_LIGHT, SNOW, STONE, STONE_DARK, SUN, WHITE)
from pixel import Canvas, write

W, H = 320, 96
HORIZON = 58          # top of the lake
rnd = random.Random(2611)
c = Canvas(W, H)

# ---- sky: colour bands, lighter toward the horizon --------------------------
for y0, y1, col in ((0, 14, SKY), (14, 30, SKY_LIGHT), (30, HORIZON, MIST)):
    c.rect(0, y0, W, y1 - y0, col)

# ---- sun (drawn first so the peaks can sit in front of it) ---------------------
SUN_X, SUN_Y, R = 232, 22, 7
for y in range(-R - 2, R + 3):
    for x in range(-R - 2, R + 3):
        d = (x * x + y * y) ** 0.5
        if d <= R:
            c.px(SUN_X + x, SUN_Y + y, SUN)
        elif d <= R + 1.6 and (x + y) % 2 == 0:
            c.px(SUN_X + x, SUN_Y + y, ORANGE)

# ---- mountains: distinct peaks, low behind the text, tall on the right ---------
# (centre x, peak top y, half width). Peaks left of x=200 stay below y=38 near the text.
PEAKS = [(20, 44, 34), (70, 40, 40), (130, 42, 36), (190, 34, 44), (262, 14, 62), (312, 28, 40)]
BASE = HORIZON
top_at, owner = [], []
for x in range(W):
    best, who = BASE, None
    for i, (cx, top, hw) in enumerate(PEAKS):
        h = top + abs(x - cx) * (BASE - top) / hw
        if h < best:
            best, who = h, i
    top_at.append(int(best))
    owner.append(who)
for x in range(W):
    t, i = top_at[x], owner[x]
    if i is None:
        continue
    cx, ptop, hw = PEAKS[i]
    sunny = x <= cx                                   # sun is to the left: left faces lit
    snow_line = ptop + (BASE - ptop) * 0.32 + ((x * 7) % 5) - 2
    for y in range(t, BASE):
        if y < snow_line:
            col = SNOW if sunny or (x + y) % 2 else STONE
        else:
            col = STONE if sunny else (STONE_DARK if (x + y) % 2 else STONE)
        c.px(x, y, col)
    c.px(x, t, WHITE if top_at[x] < snow_line else STONE)

def ridge(base, amp, seed, step=1):
    """A gently wandering skyline for the pine hills."""
    r = random.Random(seed)
    h, out, slope = base, [], 0
    for x in range(W):
        if x % step == 0:
            slope = max(-2, min(2, slope + r.choice((-1, 0, 1))))
            h = max(base - amp, min(base + 4, h + slope * 0.6))
        out.append(int(h))
    return out


# ---- near hills with pines ----------------------------------------------------
near = ridge(50, 6, 11, step=2)
for x, top in enumerate(near):
    c.rect(x, top, 1, HORIZON - top, PINE_DARK)


def pine(x, base, h, dark, light):
    for j in range(h):
        half = max(0, (j * 3) // 4 // 2 + (j % 3 == 2))
        c.rect(x - half, base - h + j, 2 * half + 1, 1, dark)
        if half > 1 and j % 3 == 2:
            c.px(x - half + 1, base - h + j, light)
    c.rect(x, base, 1, 2, BROWN_DARK)


for x in range(4, W, 7):
    pine(x + rnd.randint(-2, 2), near[min(x, W - 1)] + 3, rnd.randint(7, 12), PINE_DARK, PINE)

# ---- lake ---------------------------------------------------------------------
for y0, y1, col in ((HORIZON, 66, SKY), (66, 76, BLUE), (76, 84, DEEP)):
    c.rect(0, y0, W, y1 - y0, col)
# mirrored ridge reflection (dithered)
for x, top in enumerate(near):
    depth = (HORIZON - top) // 2
    for y in range(HORIZON, HORIZON + depth):
        if (x + y) % 2 == 0:
            c.px(x, y, BLUE)
# sun glitter column
for y in range(HORIZON + 1, 80, 2):
    w = 6 - (y - HORIZON) // 5
    c.rect(SUN_X - w // 2 + (y % 3) - 1, y, max(w, 1), 1, SUN)

# ---- foreground bank -----------------------------------------------------------
for x in range(W):
    top = 84 + int(2 * ((x * 13) % 7 > 3))
    c.rect(x, top, 1, H - top, LEAF)
    c.px(x, top, LEAF_LIGHT)
    if x % 5 == 0:
        c.px(x, top - 1, LEAF_LIGHT)
for x in (6, 300):                       # two big foreground pines framing the scene
    for j in range(30):
        half = j // 3 + (1 if j % 4 == 3 else 0)
        c.rect(x - half, 58 + j, 2 * half + 1, 1, PINE_DARK if j % 4 else PINE)
    c.rect(x - 1, 88, 3, 8, BROWN)

# ---- animated: clouds drift ---------------------------------------------------------
CLOUD = ["....wwww......",
         "..wwwwwwww.ww.",
         ".wwwwwwwwwwwww",
         "wwwwwwwwwwwwww",
         ".mmmmmmmmmmmm."]
with c.group("cloud"):
    for cx, cy in ((200, 6), (236, 36), (-70, 4), (120, 38)):
        c.sprite(CLOUD, {"w": WHITE, "m": MIST}, cx, cy)

# ---- name -------------------------------------------------------------------------
NAME = "PRIYANSHU BISHT"
TX, TY = 18, 8
c.text(NAME, TX + 1, TY + 1, NIGHT, scale=2)          # drop shadow
c.text(NAME, TX, TY, WHITE, scale=2)
c.text("FINDING SIGNAL IN NOISY DATA", TX, TY + 20, NIGHT)
sub_w = Canvas.text_width("FINDING SIGNAL IN NOISY DATA")

# ---- animated: blinking cursor after the tagline ------------------------------------
with c.group("cur"):
    c.rect(TX + sub_w + 2, TY + 20, 4, 7, CORAL)

# ---- animated: birds crossing ---------------------------------------------------------
BIRD_UP = ["#...#", ".#.#.", "..#.."]
BIRD_DN = [".....", "#####", "..#.."]
# two frames (wings up / down), each flying across and blinking in turn; groups do not nest
with c.group("flapA"):
    for bx, by in ((-40, 20), (-52, 26)):
        c.sprite(BIRD_UP, {"#": INK}, bx, by)
with c.group("flapB"):
    for bx, by in ((-40, 20), (-52, 26)):
        c.sprite(BIRD_DN, {"#": INK}, bx, by)

# ---- boat with sonar pings ----------------------------------------------------------------
BOAT = ["......#.......",
        "......#.......",
        ".....##s......",
        "......#.......",
        "OOOOOOOOOOOOOO",
        ".ooooooooooo..",
        "..oooooooo...."]
BX, BY = 120, 61
with c.group("boat"):
    c.sprite(BOAT, {"#": INK, "s": SUN, "O": CORAL, "o": ORANGE}, BX, BY)
    c.rect(BX + 2, BY + 7, 10, 1, SKY_LIGHT)      # wake
for i, r in enumerate((4, 7, 10)):
    with c.group(f"ping p{i}"):
        cx, cy = BX + 7, BY + 9
        for x in range(-r * 2, r * 2 + 1):
            for y in range(0, r + 1):
                d = ((x / 2) ** 2 + y * y) ** 0.5
                if r - 0.5 <= d < r + 0.5 and cy + y < 84:
                    c.px(cx + x, cy + y, SUN)

# ---- lake shimmer -------------------------------------------------------------------------
with c.group("shim"):
    for x, y in ((30, 64), (70, 70), (180, 67), (230, 72), (290, 65), (100, 79), (210, 80)):
        c.rect(x, y, 5, 1, MIST)

CSS = (
    ".cur{animation:blink 1s steps(1) infinite}@keyframes blink{50%{opacity:0}}"
    ".cloud{animation:drift 60s linear infinite}@keyframes drift{to{transform:translateX(120px)}}"
    "@keyframes fly{from{transform:translateX(0)}to{transform:translateX(380px)}}"
    ".flapA{animation:fly 16s linear infinite,fa .5s steps(1) infinite}"
    ".flapB{animation:fly 16s linear infinite,fb .5s steps(1) infinite}"
    "@keyframes fa{50%{opacity:0}}@keyframes fb{0%{opacity:0}50%{opacity:1}}"
    ".boat{animation:bob 2s steps(2) infinite}@keyframes bob{50%{transform:translateY(1px)}}"
    ".ping{opacity:0;animation:ping 2.4s steps(1) infinite}.p1{animation-delay:.4s}.p2{animation-delay:.8s}"
    "@keyframes ping{0%{opacity:0}10%,40%{opacity:1}50%,100%{opacity:0}}"
    ".shim{animation:shim 3s steps(3) infinite}@keyframes shim{50%{transform:translateX(3px)}}"
    # reduced motion: show one ping ring and hide the off-screen birds' second frame
    "@media (prefers-reduced-motion: reduce){.ping{opacity:1}.flapB{opacity:0}}"
)

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "pixel")
    os.makedirs(out, exist_ok=True)
    svg = c.svg("Priyanshu Bisht: finding signal in noisy data",
                "A pixel-art Himalayan lake in the morning: snowy peaks, pine hills, a small boat "
                "sending sonar pings into the water, clouds drifting and birds flying past.",
                css=CSS, scale=5)
    write(os.path.join(out, "header.svg"), svg)
    print("header.svg", len(svg.encode()), "bytes")
