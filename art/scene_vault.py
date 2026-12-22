"""Sentinel Vault: a night vault where log sheets drop into the newest chained
block, and a sneaky pencil-wielding figure trips the alarm on an old block."""
import os
import sys

from pixel import Canvas, write
from palette import (INK, NIGHT, DEEP, BLUE, SKY, WHITE, SNOW, STONE_DARK,
                     STONE, PINE, LEAF, LEAF_LIGHT, SUN, ORANGE, CORAL, RED,
                     SAND, PINK, BROWN_DARK)

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "assets", "pixel", "vault.svg")

W, H = 160, 96
BLOCK_W, BLOCK_H = 22, 26
BLOCK_Y = 50
BLOCK_XS = [38, 70, 102, 134]          # oldest -> newest

c = Canvas(W, H)

# ---------------------------------------------------------------- room
c.rect(0, 0, W, 8, NIGHT)              # ceiling
c.rect(0, 8, W, 2, STONE_DARK)         # beam
for x in range(4, W, 12):
    c.px(x, 8, STONE)                  # rivets
c.rect(0, 10, W, 32, DEEP)             # upper wall
for row, y in enumerate(range(17, 42, 8)):          # big stone courses
    c.rect(0, y, W, 1, NIGHT)
    for x in range(8 * (row % 2), W, 16):
        c.rect(x, y - 7 if y > 17 else 10, 1, 7 if y > 17 else 7, NIGHT)
c.rect(0, 42, W, 18, BLUE)             # wainscot
c.rect(0, 42, W, 1, SKY)
c.rect(0, 60, W, 2, STONE_DARK)        # skirting
c.rect(0, 62, W, 22, STONE_DARK)       # floor
c.rect(0, 62, W, 1, NIGHT)
c.rect(0, 73, W, 1, NIGHT)
for x in range(10, W, 24):
    c.rect(x, 63, 1, 10, NIGHT)
for x in range(22, W, 24):
    c.rect(x, 74, 1, 10, NIGHT)

# vault door on the back wall (left)
cx, cy, r = 19, 27, 14
for y in range(cy - r - 1, cy + r + 2):
    for x in range(cx - r - 1, cx + r + 2):
        d2 = (x - cx) ** 2 + (y - cy) ** 2
        if d2 <= (r + 1) ** 2:
            col = INK
            if d2 <= r * r:
                col = STONE if (x - cx) + (y - cy) < 6 else STONE_DARK
            if d2 <= (r - 3) ** 2:
                col = SNOW if (x - cx) + (y - cy) < -6 else STONE
            if (r - 4) ** 2 < d2 <= (r - 3) ** 2:
                col = INK
            c.px(x, y, col)
# bolts on the rim
for bx, by in [(cx, cy - r + 1), (cx, cy + r - 1), (cx - r + 1, cy), (cx + r - 1, cy)]:
    c.px(bx, by, SUN)
# spoked wheel
for k in range(-5, 6):
    c.px(cx + k, cy, INK)
    c.px(cx, cy + k, INK)
for k in range(-3, 4):
    c.px(cx + k, cy + k, INK)
    c.px(cx + k, cy - k, INK)
c.rect(cx - 1, cy - 1, 3, 3, SUN)
c.px(cx, cy, ORANGE)

# pendant lamps (warm and cosy)
LAMP = [
    "..kk..",
    ".kook.",
    "koyyok",
    "kkwwkk",
]
for lx in (82, 114):
    c.rect(lx + 2, 10, 2, 6, INK)
    c.sprite(LAMP, {"k": INK, "o": ORANGE, "y": SUN, "w": WHITE}, lx, 16)
    c.px(lx + 2, 20, SUN)
    c.px(lx + 3, 20, SUN)

# risk gauge on the wall: rule-based user risk score (needle low at rest)
GX, GY, GW, GH = 4, 45, 15, 10
GCX, GCY = GX + 7, GY + 8                              # needle pivot
c.rect(GX, GY, GW, GH, INK)
c.rect(GX + 1, GY + 1, GW - 2, GH - 2, SNOW)
for y in range(GY + 1, GCY + 1):
    for x in range(GX + 1, GX + GW - 1):
        d2 = (x - GCX) ** 2 + (y - GCY) ** 2
        if 16 <= d2 <= 36:
            dx = x - GCX
            c.px(x, y, LEAF if dx <= -3 else (RED if dx >= 3 else SUN))
c.px(GCX, GCY, INK)


def needle(side, col):
    for k in (1, 2):                     # stays inside the dial arc
        c.px(GCX + side * k, GCY - k, col)

needle(-1, INK)

# alarm beacon above the oldest block (off at rest)
BEACON = [
    "...kkkk...",
    "..kssssk..",
    ".kssksssk.",
    ".ksskssak.",
    ".ksskssak.",
    ".ksssssak.",
    ".ksskssak.",
    "kkkkkkkkkk",
    "kddddddddk",
    "kkkkkkkkkk",
]
BEACON_X, BEACON_Y = 44, BLOCK_Y - 15
c.sprite(BEACON, {"k": INK, "s": STONE, "a": STONE_DARK, "d": STONE_DARK},
         BEACON_X, BEACON_Y)
c.rect(BEACON_X + 4, BEACON_Y + 10, 2, 5, INK)       # bracket to the block

# shadows under blocks
for bx in BLOCK_XS:
    c.rect(bx + 1, BLOCK_Y + BLOCK_H, BLOCK_W, 2, NIGHT)

# --------------------------------------------------------------- blocks
PADLOCK = [
    "..kkk..",
    ".kwwwk.",
    ".kw.wk.",
    "kkkkkkk",
    "kyyyyok",
    "kyykyok",
    "kyykyok",
    "kooooo k".replace(" ", ""),
    "kkkkkkk",
]
PAD_PAL = {"k": INK, "w": WHITE, "y": SUN, "o": ORANGE}


def block(x, y, slot=False):
    w, h = BLOCK_W, BLOCK_H
    c.rect(x, y, w, h, INK)
    c.rect(x + 1, y + 1, w - 2, h - 2, STONE)
    c.rect(x + 1, y + 1, w - 2, 3, SUN)                # top trim
    c.rect(x + 1, y + 4, w - 2, 1, ORANGE)
    c.rect(x + 1, y + h - 5, w - 2, 1, SUN)            # bottom trim
    c.rect(x + 1, y + h - 4, w - 2, 3, ORANGE)
    c.rect(x + 1, y + 5, 1, h - 10, SNOW)              # lit edge
    c.rect(x + w - 3, y + 5, 2, h - 10, STONE_DARK)    # shade
    for rx in (x + 3, x + w - 4):                      # rivets
        c.px(rx, y + 2, ORANGE)
        c.px(rx, y + h - 3, SUN)
    if slot:
        c.rect(x + 6, y + 2, w - 12, 1, INK)
    c.sprite(PADLOCK, PAD_PAL, x + (w - 7) // 2, y + 9)


for bx in BLOCK_XS[:-1]:
    block(bx, BLOCK_Y)

# chain: bar -> ring -> bar across every gap (block i hashes into block i+1)
RING = [
    ".kkkkkkk.",
    "kyyyyyyyk",
    "kykkkkkok",
    "kyk...kok",
    "kyk...kok",
    "kokkkkkak",
    "kooooooak",
    ".kkkkkkk.",
]
BAR = ["kkkkkkk", "kyyyyyk", "koooook", "kkkkkkk"]
CHAIN_PAL = {"k": INK, "y": SUN, "o": ORANGE, "a": BROWN_DARK}
CHAIN_Y = BLOCK_Y + 10


def chain(gx):
    """gx = first x of the gap between two blocks (gap is 10 px wide)."""
    c.sprite(BAR, CHAIN_PAL, gx + 6, CHAIN_Y + 2)       # right bar, behind ring
    c.sprite(RING, CHAIN_PAL, gx, CHAIN_Y)
    c.sprite(BAR, CHAIN_PAL, gx - 4, CHAIN_Y + 2)       # left bar, in front


for bx in BLOCK_XS[1:-1]:
    chain(bx - 10)

# ------------------------------------------------------- log sheet chute
SHEET = [
    "wwwwww",
    "wkkkkw",
    "wwwwww",
    "wkkkws",
    "wwwwws",
    "wkkkks",
    "wsssss",
]
SHEET_X, SHEET_Y = 142, BLOCK_Y - 11
with c.group("drop"):
    c.sprite(SHEET, {"w": WHITE, "k": INK, "s": SNOW}, SHEET_X, SHEET_Y)

# chute (in front of the sheet so it hides inside)
CH_X = 139
CH_B = BLOCK_Y - 16                                  # chute mouth row
c.rect(CH_X, 0, 12, CH_B + 1, INK)
c.rect(CH_X + 1, 0, 10, CH_B + 1, STONE)
c.rect(CH_X + 1, 0, 2, CH_B + 1, SNOW)
c.rect(CH_X + 8, 0, 3, CH_B + 1, STONE_DARK)
for y in (6, 16, 26):
    c.rect(CH_X, y, 12, 1, INK)
    c.rect(CH_X + 1, y + 1, 10, 1, SNOW)
c.rect(CH_X - 1, CH_B, 14, 4, INK)                   # mouth rim
c.rect(CH_X, CH_B + 1, 12, 1, SUN)
c.rect(CH_X, CH_B + 2, 12, 1, ORANGE)

# newest block in front of the falling sheet
block(BLOCK_XS[-1], BLOCK_Y, slot=True)
chain(BLOCK_XS[-1] - 10)

# ------------------------------------------------------- chain shimmer
for i, bx in enumerate(BLOCK_XS[:-1]):
    gx = bx + BLOCK_W
    with c.group("shine", style=f"animation-delay:{i * 0.4:.1f}s"):
        c.rect(gx + 1, CHAIN_Y + 1, 3, 1, WHITE)
        c.px(gx + 1, CHAIN_Y + 2, WHITE)
        c.rect(gx - 3, CHAIN_Y + 3, 2, 1, WHITE)
        c.rect(gx + 7, CHAIN_Y + 3, 2, 1, WHITE)

# ------------------------------------------------------- sneaky figure
SNEAK = [
    "...kkkkk.......",
    "..kgggggk......",
    ".kgggggggk.....",
    ".kggkkkkkgk....",
    "kgggkwkwkgk....",
    "kgggkkkkkgk....",
    "kpgggggggk.....",
    "kpggggggggkkkkk",
    "kpggggggk.ryyys",
    "kppgggggk.kkkkk",
    ".kpppppk.......",
    "..k...k........",
    ".kk...kk.......",
]
SNEAK_PAL = {"k": INK, "g": LEAF_LIGHT, "p": LEAF, "w": WHITE,
             "r": PINK, "y": SUN, "s": SAND}
FIG_X, FIG_Y = 8, BLOCK_Y + 13
with c.group("sneak"):
    c.rect(FIG_X + 1, FIG_Y + 13, 8, 1, NIGHT)        # little shadow
    c.sprite(SNEAK, SNEAK_PAL, FIG_X, FIG_Y)

# ------------------------------------------------------- alarm flash
bx0 = BLOCK_XS[0]
with c.group("alarm"):
    # beacon lit red with a white "!"
    lit = [
        "...kkkk...",
        "..krrrrk..",
        ".krrwrrrk.",
        ".krrwrrck.",
        ".krrwrrck.",
        ".krrrrrck.",
        ".krrwrrck.",
    ]
    c.sprite(lit, {"k": INK, "r": RED, "c": CORAL, "w": WHITE}, BEACON_X, BEACON_Y)
    # rays
    for dx, dy in [(-3, 1), (-2, 2), (12, 1), (11, 2), (-3, 5), (12, 5)]:
        c.px(BEACON_X + dx, BEACON_Y + dy, SUN)
    c.rect(BEACON_X + 4, BEACON_Y - 3, 2, 2, SUN)
    # block glows red
    c.rect(bx0 - 1, BLOCK_Y - 1, BLOCK_W + 2, 1, RED)
    c.rect(bx0 - 1, BLOCK_Y + BLOCK_H, BLOCK_W + 2, 1, RED)
    c.rect(bx0 - 1, BLOCK_Y - 1, 1, BLOCK_H + 2, RED)
    c.rect(bx0 + BLOCK_W, BLOCK_Y - 1, 1, BLOCK_H + 2, RED)
    c.sprite(PADLOCK, {"k": INK, "w": WHITE, "y": RED, "o": CORAL},
             bx0 + (BLOCK_W - 7) // 2, BLOCK_Y + 9)
    # risk needle swings into the red
    needle(-1, SNOW)
    needle(+1, RED)
    c.px(GCX, GCY, INK)
    # zap where the pencil touched
    for dx, dy in [(-1, 18), (-2, 17), (-3, 16), (-1, 24), (-2, 25), (-3, 26)]:
        c.px(bx0 + dx, BLOCK_Y + dy, SUN)

# ------------------------------------------------------- label bar
c.rect(0, 84, W, 12, NIGHT)
label = "SENTINEL VAULT"
c.text(label, (W - Canvas.text_width(label)) // 2, 86, WHITE)

CSS = (
    ".drop{animation:drop 4s steps(1,end) infinite}"
    "@keyframes drop{0%{transform:translate(0,-12px)}10%{transform:translate(0,-8px)}"
    "20%{transform:translate(0,-4px)}30%,60%{transform:translate(0,0)}"
    "70%{transform:translate(0,4px)}80%{transform:translate(0,8px)}"
    "90%,100%{transform:translate(0,12px)}}"
    ".sneak{animation:sneak 6s steps(1,end) infinite}"
    "@keyframes sneak{0%{transform:translate(0,0)}"
    "8%{transform:translate(2px,-1px)}12%{transform:translate(4px,0)}"
    "20%{transform:translate(6px,-1px)}24%{transform:translate(8px,0)}"
    "32%{transform:translate(10px,-1px)}36%{transform:translate(12px,0)}"
    "40%,50%{transform:translate(16px,0)}52%{transform:translate(9px,-2px)}"
    "55%{transform:translate(3px,-1px)}58%,100%{transform:translate(0,0)}}"
    ".alarm{opacity:0;animation:alarm 6s steps(1,end) infinite}"
    "@keyframes alarm{0%,40%{opacity:0}42%{opacity:1}47%{opacity:0}"
    "50%{opacity:1}55%{opacity:0}58%{opacity:1}63%,100%{opacity:0}}"
    ".shine{opacity:0;animation:shine 3s steps(1,end) infinite}"
    "@keyframes shine{0%,70%{opacity:0}75%{opacity:1}85%,100%{opacity:0}}"
)

svg = c.svg(
    "Sentinel Vault",
    "Pixel-art vault at night: log sheets drop into the newest of four padlocked "
    "blocks joined by a gold chain; a sneaky hooded figure with a pencil tiptoes "
    "up to the oldest block, which flashes red as an alarm blinks and the figure "
    "is pushed back while a wall risk gauge swings to red.",
    css=CSS, scale=4)
write(OUT, svg)

if __name__ == "__main__":
    if "--ascii" in sys.argv:
        print(c.ascii())
    if "--rest" in sys.argv:            # what reduced-motion users see
        keep = list(c.root["layers"])
        c.root["layers"][:] = [n for n in keep if n.get("cls") not in ("alarm", "shine")]
        print(c.ascii())
        c.root["layers"][:] = keep
    print(OUT, len(svg.encode("utf-8")), "bytes")
