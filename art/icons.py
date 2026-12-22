"""Five 12x12 pixel icons for the skills list: sense, detect, serve, show, prove.
Writes ../assets/pixel/icon-*.svg. Each icon sits on a small rounded NIGHT tile so it
reads on both GitHub's light and dark themes."""
import os

from palette import LEAF_LIGHT, NIGHT, ORANGE, SKY_LIGHT, SNOW, STONE, SUN, CORAL, PINK
from pixel import Canvas, write

TILE = ["..nnnnnnnnnnnn..",
        ".nnnnnnnnnnnnnn.",
        "nnnnnnnnnnnnnnnn"]
ICONS = {
    # antenna mast with signal waves
    "sense": ({"a": SKY_LIGHT, "m": SNOW, "s": STONE}, [
        "............",
        ".a........a.",
        "a..a....a..a",
        "a.a..mm..a.a",
        "a.a..mm..a.a",
        "a..a.ss.a..a",
        ".a...ss...a.",
        ".....ss.....",
        "....ssss....",
        "...ss..ss...",
        "..ss....ss..",
        "............"]),
    # magnifier over a blip
    "detect": ({"g": SNOW, "l": SKY_LIGHT, "h": ORANGE, "b": CORAL}, [
        "............",
        "...gggg.....",
        "..gllllg....",
        ".gllbblg....",
        ".glbbbbg....",
        ".gllbblg....",
        "..gllllg....",
        "...gggghh...",
        ".......hhh..",
        "........hhh.",
        ".........hh.",
        "............"]),
    # plug with a spark: serving data
    "serve": ({"p": STONE, "w": SNOW, "y": SUN}, [
        "............",
        "...w..w.....",
        "...w..w..y..",
        "..pppppp.yy.",
        "..pppppp..y.",
        "..pppppp.y..",
        "...pppp.....",
        "....pp......",
        "....pp......",
        "....pp......",
        "...pp.......",
        "............"]),
    # map pin on a little map: showing results
    "show": ({"r": PINK, "w": SNOW, "m": LEAF_LIGHT, "s": SKY_LIGHT}, [
        "............",
        "....rrrr....",
        "...rrrrrr...",
        "...rrwwrr...",
        "...rrwwrr...",
        "...rrrrrr...",
        "....rrrr....",
        ".mmmmrrmmss.",
        ".mmssmmmmss.",
        ".ssssmmmsss.",
        ".mmssssmmmm.",
        "............"]),
    # chain link: proof that logs were not changed
    "prove": ({"c": SUN, "o": ORANGE}, [
        "............",
        "......cccc..",
        ".....c....c.",
        ".....c....c.",
        "..cccooo..c.",
        ".c...o.c.c..",
        ".c..c.o...c.",
        ".c..ooccc...",
        ".c....c.....",
        ".c....c.....",
        "..cccc......",
        "............"]),
}

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "pixel")
    os.makedirs(out, exist_ok=True)
    for name, (pal, rows) in ICONS.items():
        c = Canvas(16, 16)
        c.sprite(TILE, {"n": NIGHT}, 0, 0)
        c.rect(0, 3, 16, 10, NIGHT)
        c.sprite(TILE[::-1], {"n": NIGHT}, 0, 13)
        c.sprite(rows, pal, 2, 2)
        svg = c.svg(f"{name} icon", f"Pixel icon for {name}", scale=2)
        write(os.path.join(out, f"icon-{name}.svg"), svg)
        print(name, len(svg))
