"""Debris-Detection scene: a survey boat tows a side-scan sonar towfish; two
sonar fans sweep the seabed, where a tyre, a rusty drum and a ghost net lie.
Detection boxes blink around the tyre and the drum; fish swim past."""
import math
import os
import random

import pixel
from palette import (INK, SNOW, NIGHT, DEEP, BLUE, SKY, SKY_LIGHT, MIST, WHITE,
                     STONE_DARK, STONE, PINE_DARK, PINE, LEAF, LEAF_LIGHT,
                     SUN, ORANGE, CORAL, RED, BROWN_DARK, BROWN, SAND)

W, H = 160, 96
SCENE_H = 84
SURFACE = 18
rng = random.Random(7)
c = pixel.Canvas(W, H)


def seabed_y(x):
    """Top row of sand at column x."""
    return 71 + round(1.6 * math.sin(x / 11.0) + 1.0 * math.sin(x / 5.3 + 1.0))


def line(x0, y0, x1, y1, color):
    dx, dy = abs(x1 - x0), -abs(y1 - y0)
    sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
    err = dx + dy
    while True:
        c.px(x0, y0, color)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


# ---------------------------------------------------------------- sky
c.rect(0, 0, W, 11, SKY_LIGHT)
c.rect(0, 11, W, SURFACE - 11, MIST)
for x in range(0, W, 2):
    c.px(x, 11, SKY_LIGHT)
# sun
SUN_SPR = [
    "..kkkk..",
    ".kyyyyk.",
    "kyyyyyok",
    "kyyyyyok",
    "kyyyyook",
    ".kooook.",
    "..kkkk..",
]
c.sprite(SUN_SPR, {"k": ORANGE, "y": SUN, "o": ORANGE}, 140, 2)
# clouds
CLOUD = [
    "...wwww.....",
    ".wwwwwwww...",
    "wwwwwwwwwwww",
    ".mmmmmmmmmm.",
]
c.sprite(CLOUD, {"w": WHITE, "m": MIST}, 96, 3)
c.sprite(CLOUD[1:], {"w": WHITE, "m": MIST}, 62, 7)

# ---------------------------------------------------------------- water bands
c.rect(0, SURFACE, W, 12, SKY)
c.rect(0, SURFACE + 12, W, 18, BLUE)
c.rect(0, SURFACE + 30, W, SCENE_H - SURFACE - 30, DEEP)
# band edges: a dithered row between bands so the banding reads as depth
for x in range(0, W, 2):
    c.px(x, SURFACE + 12, SKY)
    c.px(x + 1, SURFACE + 30, BLUE)


def waves(phase):
    """Surface strip y=SURFACE-2..SURFACE+1, periodic with period 8."""
    for x in range(W):
        p = (x + phase) % 8
        c.px(x, SURFACE - 2, MIST)
        c.px(x, SURFACE - 1, SKY if p in (2, 3, 4) else MIST)
        c.px(x, SURFACE, WHITE if p in (1, 5) else (SKY_LIGHT if p in (2, 3, 4) else SKY))
        c.px(x, SURFACE + 1, SKY_LIGHT if p in (6, 7, 0) else SKY)


waves(0)
with c.group("wv"):
    waves(4)

# ---------------------------------------------------------------- seabed
for x in range(W):
    top = seabed_y(x)
    c.rect(x, top, 1, SCENE_H - top, SAND)
    c.px(x, top, ORANGE)
    c.rect(x, 79 + (x // 7) % 2, 1, SCENE_H, BROWN)
for _ in range(26):
    x = rng.randrange(W)
    y = rng.randrange(seabed_y(x) + 2, SCENE_H)
    c.px(x, y, BROWN_DARK if y >= 79 else BROWN)

# ---------------------------------------------------------------- sonar fans
APEX = (84, 45)
LEFT_FAN = ((6, 72), (58, 72))     # far edge, near edge at the seabed
RIGHT_FAN = ((110, 72), (156, 72))


def in_fan(x, y, a, b):
    ax, ay = APEX
    if y <= ay or y >= seabed_y(x):
        return False
    # angle between the two rays (cross-product sign test)
    def side(px_, py_):
        return (px_ - ax) * (y - ay) - (py_ - ay) * (x - ax)
    s1, s2 = side(*a), side(*b)
    return (s1 <= 0 <= s2) or (s2 <= 0 <= s1)


with c.group("beam"):
    for fan in (LEFT_FAN, RIGHT_FAN):
        for y in range(APEX[1] + 1, SCENE_H):
            for x in range(W):
                if not in_fan(x, y, *fan):
                    continue
                d = math.hypot(x - APEX[0], y - APEX[1])
                if int(d) % 9 == 0 and d > 8:
                    c.px(x, y, SKY_LIGHT)          # ping wavefront
                elif (x + y) % 2 == 0 and (y % 2 == 0 or d > 18):
                    c.px(x, y, SKY_LIGHT)          # translucent checker

# ---------------------------------------------------------------- seabed debris
# ghost net: a dark tangle with a light mesh, a float and a trailing line
net_cx, net_cy = 52, 72
for y in range(63, SCENE_H):
    for x in range(40, 66):
        dx, dy = (x - net_cx) / 12.5, (y - net_cy) / 7.0
        r = dx * dx + dy * dy
        if r <= 1.0 and y <= seabed_y(x) + 2:
            edge = r > 0.78
            if edge:
                c.px(x, y, INK)
            elif (x + y) % 3 == 0 or (x - y) % 3 == 0:
                c.px(x, y, LEAF_LIGHT)
            else:
                c.px(x, y, PINE if y < net_cy else PINE_DARK)
# loose strands and a float rising from the tangle
for x, y in ((47, 62), (47, 61), (48, 60), (48, 59), (49, 58), (49, 57), (49, 56)):
    c.px(x, y, LEAF_LIGHT)
FLOAT = [".kk.", "kwok", "kock", ".kk."]
c.sprite(FLOAT, {"k": INK, "w": WHITE, "o": ORANGE, "c": CORAL}, 48, 52)
for x, y in ((60, 63), (61, 62), (62, 62), (63, 61)):
    c.px(x, y, LEAF_LIGHT)

# tyre: a half-buried ring lying tilted on the sand
TX, TY = 26, 70
for y in range(TY - 7, TY + 7):
    for x in range(TX - 10, TX + 11):
        dx, dy = (x - TX) / 9.5, (y - TY) / 6.0
        ro = dx * dx + dy * dy
        ix, iy = (x - TX) / 4.5, (y - TY) / 2.2
        ri = ix * ix + iy * iy
        if ro > 1.0:
            continue
        if ri < 1.0:
            col = BROWN if y < TY else SAND        # sand seen through the hole
        elif ro > 0.72 or ri < 1.35:
            col = INK
        elif ro > 0.5 and x % 3 == 0:
            col = INK                              # tread blocks
        elif (x - TX) < 0 and y < TY:
            col = STONE
        else:
            col = STONE_DARK
        c.px(x, y, col)
# sand drifts over the lower rim
for x in range(TX - 11, TX + 12):
    top = max(seabed_y(x) + 2, TY + 3)
    c.rect(x, top, 1, 79 - top, SAND)
    if top == TY + 3:
        c.px(x, top, ORANGE)

# rusty drum: upright, a little sunk, ribs and rust patches
DRUM = [
    ".kkkkkkkkk.",
    "kbbbbbbbbbk",
    "kkkkkkkkkkk",
    "kcrrrrrrdrk",
    "kcrrrrrrdrk",
    "kdddddddddk",
    "kcrrrbrrdrk",
    "kcrrbbrrdrk",
    "kcrrrrrrdrk",
    "kdddddddddk",
    "kcrrrrrbdrk",
    "kcrrrrrrdrk",
]
c.sprite(DRUM, {"k": INK, "b": BROWN, "c": CORAL, "r": RED, "d": BROWN_DARK}, 122, 60)
for x in range(120, 136):
    top = max(seabed_y(x), 71)
    c.rect(x, top, 1, 79 - top, SAND)
    c.px(x, top, ORANGE)

# a rock and two seaweed clumps for colour at the edges
ROCK = [".kkkk..", "kssssk.", "kslsssk", "kssssdk", ".kkkkk."]
c.sprite(ROCK, {"k": INK, "s": STONE, "l": WHITE, "d": STONE_DARK}, 146, seabed_y(148) - 3)
WEED = [
    ".g...",
    ".l.g.",
    "g.lg.",
    ".gl.g",
    ".lg.l",
    "g.l.g",
    ".gll.",
    "..g..",
]
c.sprite(WEED, {"g": LEAF, "l": LEAF_LIGHT}, 3, seabed_y(5) - 7)
c.sprite(WEED, {"g": PINE, "l": LEAF}, 101, seabed_y(103) - 7)
c.sprite(WEED[2:], {"g": LEAF, "l": LEAF_LIGHT}, 138, seabed_y(140) - 5)

# ---------------------------------------------------------------- boat, cable, towfish
BOAT = [
    "............k.............",
    "............k.............",
    "........kkkkkkkk......kkk.",
    "........kwwwwwwk.......k..",
    "........kwddwddk.......k..",
    ".kkkkkkkkwwwwwwkkkkkkk.k..",
    "kwwwwwwwwwwwwwwwwwwwwwkk..",
    ".kooooooooooooooooooook...",
    "..kooooooooooooooooook....",
    "...kccccccccccccccck......",
    "....kkkkkkkkkkkkkkk.......",
]
BX, BY = 12, 9
c.sprite(BOAT, {"k": INK, "w": WHITE, "d": DEEP, "s": MIST, "o": ORANGE, "c": CORAL}, BX, BY)
c.px(BX + 12, BY - 1, RED)  # mast light
# white wake behind the stern
for x, y in ((34, 18), (35, 18), (37, 18), (38, 19), (40, 18), (41, 18), (44, 19), (47, 18)):
    c.px(x, y, WHITE)

# tow cable from the stern A-frame down to the towfish
cable = [(BX + 23, BY + 4)]
x0, y0 = BX + 23, BY + 4
x1, y1 = 86, 40   # tow point on top of the towfish
for i in range(1, 25):
    t = i / 24
    x = x0 + (x1 - x0) * t
    y = y0 + (y1 - y0) * t + 12 * t * (1 - t)   # slight sag
    cable.append((round(x), round(y)))
for (ax, ay), (bx, by) in zip(cable, cable[1:]):
    line(ax, ay, bx, by, INK)

TOWFISH = [
    "...........kk.",
    "..kkkkkkkkkkyk",
    ".kyywyyyyyyykk",
    "kyyyyyyyyyyyyk",
    "koyyyyyyyyyyk.",
    ".koooooooook..",
    "..kkkkkkkk....",
]
c.sprite(TOWFISH, {"k": INK, "y": SNOW, "w": WHITE, "o": ORANGE}, 78, 39)   # white-grey body, orange stripe


# ---------------------------------------------------------------- detection boxes
def det_box(x0, y0, x1, y1, color):
    """YOLO-style box: 1px frame, 2px-thick corner brackets, label tab top-left."""
    c.rect(x0, y0, x1 - x0 + 1, 1, color)
    c.rect(x0, y1, x1 - x0 + 1, 1, color)
    c.rect(x0, y0, 1, y1 - y0 + 1, color)
    c.rect(x1, y0, 1, y1 - y0 + 1, color)
    for cx, cy, sx, sy in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        for i in range(4):
            c.px(cx + sx * i, cy + sy, color)
            c.px(cx + sx, cy + sy * i, color)
    c.rect(x0, y0 - 3, 8, 3, color)
    c.rect(x0 + 1, y0 - 2, 6, 1, ORANGE)


with c.group("d1"):
    det_box(14, 61, 38, 76, SUN)
with c.group("d2"):
    det_box(119, 57, 135, 75, SUN)

# ---------------------------------------------------------------- fish
FISH = [
    "..kkkk..kk",
    ".kwooookok",
    "koooooooko",
    ".kcccccckk",
    "..kkkk..k.",
]
with c.group("fish"):
    c.sprite(FISH, {"k": INK, "w": WHITE, "o": ORANGE, "c": CORAL}, 112, 25)
    c.sprite(FISH, {"k": INK, "w": WHITE, "o": SUN, "c": ORANGE}, 126, 31)

# ---------------------------------------------------------------- label bar
c.rect(0, SCENE_H, W, H - SCENE_H, NIGHT)
name = "DEBRIS-DETECTION"
c.text(name, (W - c.text_width(name)) // 2, 86, WHITE)

CSS = (
    ".wv{animation:wv 1.6s steps(1) infinite}"
    "@keyframes wv{0%{opacity:1}50%{opacity:0}}"
    ".beam{animation:bm 3.2s steps(4) infinite}"
    "@keyframes bm{0%,100%{opacity:1}50%{opacity:.35}}"
    ".d1{animation:d1 6.4s steps(1) infinite}"
    "@keyframes d1{0%{opacity:1}12%{opacity:0}18%{opacity:1}50%,100%{opacity:0}}"
    ".d2{animation:d2 6.4s steps(1) infinite}"
    "@keyframes d2{0%{opacity:0}50%{opacity:1}62%{opacity:0}68%{opacity:1}}"
    ".fish{animation:fs 8s steps(40) infinite}"
    "@keyframes fs{0%{transform:translate(52px,0)}100%{transform:translate(-148px,0)}}"
)

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "pixel")
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, "debris.svg")
    svg = c.svg(
        "Debris-Detection",
        "Pixel art: an orange survey boat tows a white side-scan sonar towfish; two sonar "
        "beams sweep the seabed where a tyre, a rusty drum and a ghost net lie, and yellow "
        "detection boxes mark the tyre and the drum while fish swim past.",
        css=CSS,
        scale=4,
    )
    pixel.write(path, svg)
    print(c.ascii())
    print(os.path.normpath(path), os.path.getsize(path), "bytes")
