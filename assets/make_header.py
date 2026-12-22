"""Generate a sonar-waterfall style header SVG for the GitHub profile README.

Deterministic (seeded) so re-running gives the same file.
Usage: python make_header.py <output.svg>
"""
import math
import random
import sys

random.seed(2611)
W, H = 1200, 300
WF_X, WF_W = 560, 640          # waterfall panel position/width
NADIR_W = 30                    # dark water-column strip in the middle
ROWS = 75                       # rows per tile
ROW_H = H / ROWS
SEG_W = 8

def waterfall_tile(buckets):
    """One tile of side-scan returns: dark nadir, bright first-bottom return beside it,
    then intensity decaying with range, with speckle. Segments are grouped into opacity
    buckets (one <path> each) to keep the file small. The tile is drawn once and reused
    with <use> below itself, so the scroll loop is seamless."""
    cx = WF_X + WF_W / 2
    for r in range(ROWS):
        y = r * ROW_H
        gain = random.uniform(0.75, 1.1)          # ping-to-ping gain variation
        x = WF_X
        while x < WF_X + WF_W:
            d = abs((x + SEG_W / 2) - cx) - NADIR_W / 2   # range from first bottom return
            if d >= 0:
                first = 0.9 if d < 10 else 0.0               # bright first-return line
                decay = 0.75 * math.exp(-d / 230)            # falloff with range
                o = gain * max(first, decay * random.uniform(0.15, 1.0))
                b = round(min(o, 0.8) * 10)
                if b >= 1:
                    buckets.setdefault(b, []).append(f"M{x:.0f} {y:.1f}h{SEG_W}v{ROW_H + 0.3:.1f}h-{SEG_W}z")
            x += SEG_W

buckets = {}
waterfall_tile(buckets)
paths = "".join(f'<path opacity="{b / 10:.1f}" d="{"".join(segs)}"/>' for b, segs in sorted(buckets.items()))

# targets: (x, y, w, h, delay_s) placed on the returns, labelled generically (no fake scores)
targets = [(640, 70, 54, 30, 0.0), (1010, 165, 64, 34, 1.4), (760, 215, 46, 28, 2.8)]

mono = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t d">
<title id="t">Priyanshu Bisht: finding signal in noisy data</title><desc id="d">An animated side-scan sonar waterfall scrolls on the right while amber boxes mark targets.</desc>
<style>
  .wf {{ animation: scroll 14s linear infinite; }}
  @keyframes scroll {{ from {{ transform: translateY(0); }} to {{ transform: translateY(-{H}px); }} }}
  .scan {{ animation: sweep 3.5s ease-in-out infinite; }}
  @keyframes sweep {{ 0%,100% {{ transform: translateY(0); opacity:.0 }} 10% {{ opacity:.9 }} 90% {{ opacity:.9 }} 50% {{ transform: translateY({H - 4}px); }} }}
  .tgt {{ opacity: 0; animation: ping 4.2s ease-out infinite; }}
  @keyframes ping {{ 0% {{ opacity:0 }} 8% {{ opacity:1 }} 60% {{ opacity:1 }} 80%,100% {{ opacity:0 }} }}
  .cursor {{ animation: blink 1.1s steps(1) infinite; }}
  @keyframes blink {{ 50% {{ opacity: 0 }} }}
  @media (prefers-reduced-motion: reduce) {{ .wf,.scan,.tgt,.cursor {{ animation: none; }} .tgt {{ opacity: 1; }} }}
</style>
<defs>
  <linearGradient id="fade" x1="0" x2="1">
    <stop offset="0" stop-color="#0b1117" stop-opacity="1"/>
    <stop offset="0.22" stop-color="#0b1117" stop-opacity="0"/>
  </linearGradient>
  <clipPath id="panel"><rect x="{WF_X}" y="0" width="{WF_W}" height="{H}"/></clipPath>
</defs>
<rect width="{W}" height="{H}" fill="#0b1117"/>

<g clip-path="url(#panel)">
  <g class="wf">
    <g id="tile" fill="#7fd1c7">{paths}</g>
    <use href="#tile" y="{H}"/>
  </g>
  <rect class="scan" x="{WF_X}" y="0" width="{WF_W}" height="2" fill="#e8fffb"/>
  {"".join(f'<g class="tgt" style="animation-delay:{d}s"><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none" stroke="#ffb454" stroke-width="2"/><text x="{x}" y="{y - 6}" font-family="{mono}" font-size="12" fill="#ffb454">target</text></g>' for x, y, w, h, d in targets)}
</g>
<rect x="{WF_X}" y="0" width="{WF_W}" height="{H}" fill="url(#fade)"/>

<g font-family="{mono}">
  <text x="56" y="92" font-size="14" fill="#5c7a80" letter-spacing="2">// signal / noise</text>
  <text x="56" y="148" font-size="44" font-weight="700" fill="#e6edf3">Priyanshu Bisht</text>
  <text x="56" y="190" font-size="19" fill="#7fd1c7">finding signal in noisy data<tspan class="cursor">_</tspan></text>
  <text x="56" y="236" font-size="14" fill="#8b9aa5">sonar  ·  forest audio  ·  auth logs  ·  urls</text>
</g>
</svg>
'''
with open(sys.argv[1], "w", encoding="utf-8", newline="\n") as f:
    f.write(svg)
print("wrote", sys.argv[1], len(svg), "bytes")
