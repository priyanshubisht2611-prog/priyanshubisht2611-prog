"""EchoSense pixel scene: a Himalayan bulbul sings at dawn in a Kumaon pine
forest; a small sensor box strapped to a trunk hears it, its LED blinks, signal
arcs pulse from the antenna and a compact 22-byte packet slides away."""
import os
import sys

from pixel import Canvas, write
from palette import (INK, NIGHT, DEEP, BLUE, SKY, SKY_LIGHT, MIST, WHITE, SNOW, STONE_DARK,
                     STONE, PINE_DARK, PINE, LEAF, LEAF_LIGHT, SUN, ORANGE, CORAL, RED,
                     BROWN_DARK, BROWN, SAND, PINK)

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(HERE, "..", "assets", "pixel")
OUT = os.path.join(OUT_DIR, "echosense.svg")

W, H = 160, 96
c = Canvas(W, H)

# ---------------------------------------------------------------- sky (bands)
for y0, y1, col in [(0, 6, SKY), (6, 18, SKY_LIGHT), (18, 34, MIST), (34, 72, SUN)]:
    c.rect(0, y0, W, y1 - y0, col)
c.rect(0, 16, W, 1, MIST)          # dithered band edges
for x in range(0, W, 2):
    c.px(x, 5, SKY_LIGHT)
    c.px(x + 1, 17, MIST)
    c.px(x, 33, SUN)

# sun (low, upper left)
SX, SY, R = 138, 17, 7
for y in range(SY - R, SY + R + 1):
    for x in range(SX - R, SX + R + 1):
        d = (x - SX) ** 2 + (y - SY) ** 2
        if d <= R * R:
            c.px(x, y, ORANGE if (x - SX) + (y - SY) > 5 else SUN)

for gx, gy in ((-4, -2), (-4, -3), (-3, -4), (-2, -4)):   # glint
    c.px(SX + gx, SY + gy, WHITE)

# clouds
CLOUD = ["...wwww.....",
         ".wwwwwwww...",
         "wwwwwwwwwwww",
         ".mmmmmmmmmm."]
c.sprite(CLOUD, {"w": WHITE, "m": SKY_LIGHT}, 6, 4)
c.sprite(CLOUD, {"w": WHITE, "m": MIST}, 80, 14)

# ---------------------------------------------------------------- mountains
def mountain(cx, top, base, slope, snow_rows, seed):
    for y in range(top, base):
        dy = y - top
        half = int(dy * slope)
        for x in range(cx - half, cx + half + 1):
            col = SKY if x <= cx + (dy // 3) - 1 else BLUE
            if dy < snow_rows + ((x * 7 + seed) % 3):
                col = WHITE if x <= cx + dy // 3 else SNOW
            c.px(x, y, col)
        if half:                                   # crisp ridge outline
            c.px(cx - half, y, DEEP)
            c.px(cx + half, y, DEEP)
    c.px(cx, top, DEEP)

mountain(146, 28, 62, 1.3, 5, 1)
mountain(36, 9, 62, 1.0, 9, 2)

# mist bank over the mountain feet
c.rect(0, 48, W, 6, MIST)
for x in range(0, W, 2):
    c.px(x, 47, MIST)

# ---------------------------------------------------------------- pines
def pine(cx, base, h, dark, mid, light):
    top = base - h
    for dy in range(h - 2):
        y = top + dy
        half = dy // 4 + dy % 4
        for x in range(cx - half, cx + half + 1):
            col = mid
            if x == cx - half:
                col = light
            elif x > cx:
                col = dark
            c.px(x, y, col)
    c.rect(cx, base - 2, 1, 2, BROWN_DARK)

c.rect(0, 54, W, 18, PINE)
for i, x in enumerate(range(4, W, 9)):
    pine(x, 60, 12 + (i * 5) % 6, PINE, PINE, LEAF)
for i, x in enumerate(range(0, W, 13)):
    pine(x + 5, 72, 18 + (i * 7) % 8, PINE_DARK, PINE_DARK, PINE)

# ---------------------------------------------------------------- ground
c.rect(0, 70, W, 14, LEAF)
c.rect(0, 70, W, 1, LEAF_LIGHT)
c.rect(0, 78, W, 6, PINE)
for x in range(0, W, 2):
    c.px(x, 77, PINE)
    c.px(x + 1, 71, LEAF_LIGHT)
for x in range(3, W, 11):               # grass tufts
    c.px(x, 74, LEAF_LIGHT); c.px(x + 2, 74, LEAF_LIGHT); c.px(x + 1, 73, LEAF_LIGHT)
for x, col in ((24, SUN), (47, PINK), (75, SUN), (88, PINK), (122, SUN), (152, PINK)):
    c.px(x, 75, col); c.px(x, 76, PINE)
# rhododendron bushes with red blooms
BUSH = ["..lll..",
        ".lgrgl.",
        "lgggggl",
        "ggrgggg",
        ".ggggg."]
for bx in (12, 60, 136):
    c.sprite(BUSH, {"l": LEAF_LIGHT, "g": LEAF, "r": RED}, bx, 73)

# ---------------------------------------------------------------- foreground tree
TX0, TX1 = 98, 111                      # trunk spans x 98..111
for y in range(0, 84):
    c.px(TX0, y, INK)
    c.px(TX1, y, INK)
    c.rect(TX0 + 1, y, 9, 1, BROWN)
    c.rect(TX0 + 10, y, 3, 1, BROWN_DARK)
    c.px(TX0 + 2, y, SAND)
for y in range(3, 84, 7):              # bark marks
    c.rect(TX0 + 5, y, 1, 3, BROWN_DARK)
    c.rect(TX0 + 8, y + 3, 1, 2, BROWN_DARK)
c.rect(TX0 - 2, 82, 18, 2, BROWN_DARK)  # root flare
c.rect(TX0 - 1, 81, 16, 1, BROWN)

# pine boughs at the top of the frame
BOUGH = ["....llll.........",
         "..lllpppplll.....",
         ".ppppppppppppppp.",
         "ppddpppddppppddpp",
         ".dd..ddd..ddd..d."]
c.sprite(BOUGH, {"p": PINE, "l": LEAF, "d": PINE_DARK}, 82, 1)
c.sprite(BOUGH, {"p": PINE, "l": LEAF, "d": PINE_DARK}, 109, 8, flip=True)

# branch reaching left to the bird
BY = 48
for x in range(26, TX0 + 1):
    th = 1 if x < 44 else 2
    c.px(x, BY - 1, INK)
    c.rect(x, BY, 1, th, BROWN)
    c.px(x, BY + th, BROWN_DARK)
    c.px(x, BY + th + 1, INK)
c.px(25, BY, INK); c.px(25, BY + 1, INK)
# small leaf tufts on the branch
TUFT = [".l.l.", "lglgl", ".ggg."]
c.sprite(TUFT, {"l": LEAF_LIGHT, "g": LEAF}, 28, BY - 4)
c.sprite(TUFT, {"l": LEAF_LIGHT, "g": LEAF}, 78, BY - 4)

# ---------------------------------------------------------------- bird (Himalayan bulbul)
BIRD = [
    "...............kk.........",
    "..............khk.........",
    ".............khk..........",
    "............khhk..........",
    "...........khhhk..........",
    "..........khhhhhkk........",
    ".........khhhhhhhhk.......",
    "........khhhhhhehhhk......",
    "........khhhhhhhhhhkkk....",
    "........khwwwwhhhhhkk.....",
    "........khwwwwwhhhk.......",
    ".......kbhhwwwwhhhk.......",
    "......kbbbhhhhhhhk........",
    ".....kbbbbbbbhhhssk.......",
    ".....kbbbbbbbbsssssk......",
    "....kddddbbbbssssssk......",
    "....kdbbbdbbsssssssk......",
    "....kddddddbssssssk.......",
    "....kdbbbdddsssssk........",
    "....kddddddssssssk........",
    "....kdddddyyyyykk.........",
    "...kddddkkooyyk...........",
    "...kdddk.kkkk.............",
    "..kdddk...................",
    "..kddk....................",
    ".kddk.....................",
    ".kdk......................",
    ".kk.......................",
]
BPAL = {"k": INK, "h": NIGHT, "w": WHITE, "e": WHITE, "b": STONE, "d": STONE_DARK,
        "s": SNOW, "y": SUN, "o": ORANGE}
BXO, BYO = 42, BY - 22
c.sprite(BIRD, BPAL, BXO, BYO)
# feet gripping the branch
for fx in (BXO + 11, BXO + 14):
    c.px(fx, BY - 1, INK)
    c.px(fx + 1, BY - 1, INK)

# ---------------------------------------------------------------- sensor box on the trunk
BOX = [
    "kkkkkkkkkkkk",
    "kssssssssssk",
    "kggddddddddk",
    "kggddddddddk",
    "kddddddddddk",
    "kddddddddddk",
    "kddddddddddk",
    "kddddddddddk",
    "kddddddddddk",
    "kkkkkkkkkkkk",
]
BOXX, BOXY = 99, 54
c.rect(TX0, BOXY + 4, TX1 - TX0 + 1, 2, CORAL)      # strap
c.rect(TX0, BOXY + 6, TX1 - TX0 + 1, 1, RED)
c.sprite(BOX, {"k": INK, "s": STONE, "d": STONE_DARK, "g": PINE}, BOXX, BOXY)
for gx in (102, 104, 106):              # mic grille
    for gy in (BOXY + 5, BOXY + 7):
        c.px(gx, gy, INK)
# antenna
AX, AY = 109, BOXY - 7
c.rect(AX, AY, 1, 7, INK)
c.px(AX, AY - 1, CORAL)

# ---------------------------------------------------------------- label bar
c.rect(0, 84, W, 12, NIGHT)
label = "ECHOSENSE"
c.text(label, (W - Canvas.text_width(label)) // 2, 86, WHITE)

# ---------------------------------------------------------------- animated layers
with c.group("led"):
    c.rect(BOXX + 1, BOXY + 2, 2, 2, LEAF_LIGHT)

NOTE1 = ["..kk", "..kk", "..k.", "kkk.", "kkk."]
NOTE2 = ["kkkkk", "k...k", "k...k", "k.kkk", "kkkkk"]
NOTE2 = [".kkkk", ".k..k", ".k..k", "kk.kk", "kk.kk"]
with c.group("n1"):
    c.sprite(NOTE1, {"k": CORAL}, BXO + 23, BYO + 0)
with c.group("n2"):
    c.sprite(NOTE2, {"k": NIGHT}, BXO + 28, BYO - 8)
with c.group("n3"):
    c.sprite(NOTE1, {"k": PINK}, BXO + 24, BYO - 17)

ARCS = [
    ["kk", "..k", "..k", "kk"],
    ["kkk", "...k", "....k", "....k", "....k", "...k", "kkk"],
]
def arc(r, col):
    # right-facing arc of radius r centred on the antenna tip
    cx, cy = AX, AY - 1
    for y in range(cy - r, cy + r + 1):
        for x in range(cx + 1, cx + r + 2):
            d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
            if abs(d - r) < 0.55 and x - cx >= abs(y - cy) * 0.6:
                c.px(x, y, col)

with c.group("a1"):
    arc(3, WHITE)
with c.group("a2"):
    arc(6, WHITE)
with c.group("a3"):
    arc(9, WHITE)

PX, PY = 124, 60
with c.group("pkt"):
    c.rect(PX, PY, 23, 11, INK)
    c.rect(PX + 1, PY + 1, 21, 9, SUN)
    c.rect(PX + 1, PY + 8, 21, 1, ORANGE)
    c.text("22B", PX + 3, PY + 2 - 0, NIGHT)

CSS = (
    "@keyframes rise{0%{transform:translateY(4px);opacity:0}15%,70%{opacity:1}"
    "100%{transform:translateY(-8px);opacity:0}}"
    ".n1,.n2,.n3{animation:rise 4s steps(6) infinite}"
    ".n1{animation-delay:-0.4s}.n2{animation-delay:-1.7s}.n3{animation-delay:-3s}"
    "@keyframes blink{0%,20%{opacity:1}25%,45%{opacity:0}50%,70%{opacity:1}75%,95%{opacity:0}}"
    ".led{animation:blink 3s steps(1) infinite}"
    "@keyframes pulse{0%,100%{opacity:.15}10%,40%{opacity:1}}"
    ".a1,.a2,.a3{animation:pulse 4s steps(4) infinite}"
    ".a2{animation-delay:.25s}.a3{animation-delay:.5s}"
    "@keyframes fly{0%{transform:translateX(-8px);opacity:0}15%{transform:translateX(0);opacity:1}"
    "75%{opacity:1}100%{transform:translateX(30px);opacity:0}}"
    ".pkt{animation:fly 4s steps(12) infinite}"
)

if __name__ == "__main__":
    os.makedirs(OUT_DIR, exist_ok=True)
    svg = c.svg("EchoSense",
                "Pixel art: at dawn in a Himalayan pine forest a Himalayan bulbul sings on a "
                "branch; a small sensor box strapped to the tree blinks its LED, sends signal "
                "arcs from its antenna and a 22B packet slides away.",
                css=CSS, scale=4)
    write(OUT, svg)
    if "--ascii" in sys.argv:
        print(c.ascii())
    print(OUT, os.path.getsize(OUT))
