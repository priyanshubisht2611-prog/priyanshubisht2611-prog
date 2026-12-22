"""Build the 'trigger sweep' oscilloscope strips for the profile README.

One channel per project. A shared amber cursor sweeps left to right every 12 s;
each detection lights up as the cursor reaches it. Output (all 880 wide):

  assets/scope-top.svg            bezel: trigger condition + timebase
  assets/scope-ch1-sonar.svg      Debris-Detection  (side-scan A-scan, a hit and a miss)
  assets/scope-ch2-acoustic.svg   EchoSense         (spectrogram, VAD gate, 22-byte uplink)
  assets/scope-ch3-ledger.svg     Sentinel Vault    (auth events, fixed windows, SHA-256 chain)
  assets/scope-ch4-url.svg        LinkPulse         (per-character URL scan, risk gauge)

Standard library only, seeded, so a rebuild produces identical files
(CI checks this with `git diff --exit-code`).
Usage: python scope/build.py        (run from the repository root)
"""
import hashlib
import math
import os
import random

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets")

W, H = 880, 96
X0, X1 = 104, 868            # trace area
TY0, TY1 = 10, 66            # trace area top/bottom
SWEEP_S, SWEEP_END = 12, 90  # sweep period, % of period the cursor spends travelling

BG, LABEL_BG = "#0b1117", "#111a22"
TRACE, AMBER, GRID, DIM, INK = "#7fd1c7", "#ffb454", "#2a3a44", "#8aa0a8", "#e6edf3"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"


def pct(x):
    """Keyframe % at which the cursor reaches x."""
    return round((x - X0) / (X1 - X0) * SWEEP_END, 1)


def lit_class(name, x):
    """CSS for a group that is dim until the cursor reaches x, then stays lit for the rest of the sweep."""
    p = pct(x)
    return (f".{name}{{animation:{name} {SWEEP_S}s linear infinite}}"
            f"@keyframes {name}{{0%,{p}%{{opacity:.22}}{min(p + 1.5, 99)}%,97%{{opacity:1}}100%{{opacity:.22}}}}")


def strip(ch, label, title, desc, body, extra_css, readout):
    css = (f".cur{{animation:cur {SWEEP_S}s linear infinite}}"
           f"@keyframes cur{{0%{{transform:translateX(0);opacity:.85}}{SWEEP_END}%{{transform:translateX({X1 - X0}px);opacity:.85}}{SWEEP_END + .1}%,100%{{transform:translateX({X1 - X0}px);opacity:0}}}}"
           + extra_css +
           # reduced motion: stop animations only; every element's resting state is its fully-lit, final state
           "@media (prefers-reduced-motion: reduce){[class]{animation:none!important}.cur{display:none}}")
    grid = "".join(f"M{x} {TY0}V{TY1}" for x in range(X0, X1 + 1, 88))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t d">
<title id="t">{title}</title><desc id="d">{desc}</desc>
<style>{css}</style>
<clipPath id="bezel"><rect width="{W}" height="{H}" rx="8"/></clipPath>
<g clip-path="url(#bezel)">
<rect width="{W}" height="{H}" fill="{BG}"/>
<rect width="96" height="{H}" fill="{LABEL_BG}"/>
<path d="{grid}M{X0} {(TY0 + TY1) // 2}H{X1}" stroke="{GRID}" stroke-width="1" stroke-dasharray="2 4"/>
<g font-family="{MONO}">
  <text x="14" y="34" font-size="13" font-weight="700" fill="{AMBER}">{ch}</text>
  <text x="14" y="54" font-size="13" font-weight="700" fill="{TRACE}">{label}</text>
  {body}
  <text x="{X0}" y="88" font-size="12" fill="{DIM}">{readout}</text>
  <text x="{W - 12}" y="88" font-size="12" fill="{TRACE}" text-anchor="end">repo ↗</text>
</g>
<line class="cur" x1="{X0}" y1="{TY0 - 4}" x2="{X0}" y2="{TY1 + 4}" stroke="{AMBER}" stroke-width="1.5"/>
</g>
</svg>
'''


def ch1_sonar():
    rnd = random.Random(2611)
    pts = []
    for i in range(0, X1 - X0 + 1, 4):
        x = X0 + i
        r = i / (X1 - X0)
        if r < 0.22:                                   # water column: near-silent
            a = rnd.uniform(0, 0.06)
        else:                                          # seabed return, decaying with range, plus speckle
            a = 0.85 * math.exp(-(r - 0.22) / 0.35) * rnd.uniform(0.3, 1.0) + rnd.uniform(0, 0.05)
            if abs(x - 560) < 12:                      # echo from the target that is found
                a = max(a, 0.9)
            if abs(x - 744) < 8:                       # weak echo from the target that is missed
                a = max(a, 0.42)
        pts.append(f"{x},{TY1 - a * (TY1 - TY0):.1f}")
    body = f'''<polyline points="{" ".join(pts)}" fill="none" stroke="{TRACE}" stroke-width="1.4"/>
  <text x="{X0 + 4}" y="{TY0 + 12}" font-size="12" fill="{DIM}">water column</text>
  <g class="e1"><rect x="540" y="{TY0}" width="40" height="{TY1 - TY0}" fill="none" stroke="{AMBER}" stroke-width="2"/>
    <text x="586" y="{TY0 + 12}" font-size="12" fill="{AMBER}">hit</text></g>
  <g class="e2"><rect x="728" y="{TY0 + 14}" width="32" height="{TY1 - TY0 - 14}" fill="none" stroke="{AMBER}" stroke-width="1.5" stroke-dasharray="4 3"/>
    <text x="766" y="{TY0 + 26}" font-size="12" fill="{AMBER}">missed</text></g>'''
    return strip("CH1", "SONAR", "CH1 sonar: Debris-Detection",
                 "A side-scan sonar A-scan. One target is detected, one is missed. Team project. Ghost-gear held-out split, 398 images: precision 0.416, recall 0.330, F1 0.368. The model is a candidate generator for analysts.",
                 body, lit_class("e1", 540) + lit_class("e2", 728),
                 "ghost-gear held-out, n=398 · P 0.416  R 0.330  F1 0.368 → analyst queue")


def ch2_acoustic():
    rnd = random.Random(11)
    sx0, sx1, cols, rows = X0, 540, 44, 8
    cw, rh = (sx1 - sx0) / cols, (TY1 - 8 - TY0) / rows
    buckets = {}
    for c in range(cols):
        for b in range(rows):
            o = rnd.uniform(0, 0.16) * (1 - b / rows)
            if 18 <= c <= 23:                          # falling two-part call
                o = max(o, 0.9 * math.exp(-((b - (7 - (c - 18) * 1.1)) ** 2) / 0.8))
            if c == 26:
                o = max(o, 0.7 * math.exp(-((b - 6) ** 2) / 0.6))
            k = round(min(o, 0.9) * 10)
            if k:
                y = TY1 - 8 - (b + 1) * rh
                buckets.setdefault(k, []).append(f"M{sx0 + c * cw:.1f} {y:.1f}h{cw + .3:.1f}v{rh + .3:.1f}h-{cw + .3:.1f}z")
    spec = "".join(f'<path opacity="{k / 10}" d="{"".join(p)}"/>' for k, p in sorted(buckets.items()))
    gate_on, gate_off = sx0 + 17 * cw, sx0 + 27.5 * cw
    gate = f"M{sx0} {TY1}H{gate_on:.0f}V{TY1 - 5}H{gate_off:.0f}V{TY1}H{sx1}"
    cells = []
    bx0, bw = 576, 12
    for i in range(22):
        x = bx0 + i * (bw + 1.5)
        cells.append(f'<rect x="{x:.1f}" y="28" width="{bw}" height="16" fill="{AMBER}"/>')
    body = f'''<g fill="{TRACE}">{spec}</g>
  <path d="{gate}" fill="none" stroke="{AMBER}" stroke-width="1.5"/>
  <text x="{sx0 + 4}" y="{TY0 + 12}" font-size="12" fill="{DIM}">spectrogram · energy gate</text>
  <g class="e1"><text x="{gate_off + 6:.0f}" y="{TY0 + 12}" font-size="12" fill="{AMBER}">bird call</text></g>
  <g class="e2">{"".join(cells)}<text x="{bx0}" y="{TY0 + 12}" font-size="12" fill="{AMBER}">22-byte LoRa-style packet</text></g>'''
    return strip("CH2", "ACOUSTIC", "CH2 acoustic: EchoSense",
                 "A spectrogram with a bird call. An energy gate opens over the call, then a 22-byte LoRa-style packet is built. Team project: the ESP32 records and energy-gates audio; BirdNET species ID and the 22-byte packing run in the edge simulator; 20 Kumaon species.",
                 body, lit_class("e1", gate_off) + lit_class("e2", bx0),
                 "ESP32 energy gate · BirdNET in edge simulator · 22-byte LoRa-style packet")


def ch3_ledger():
    rnd = random.Random(5)
    win_w = (X1 - X0) / 4
    parts, prev = [], "0" * 64
    hashes = []
    for w in range(4):
        prev = hashlib.sha256((prev + f"auth-log window {w:02d}:00").encode()).hexdigest()
        hashes.append(prev)
    ticks = []
    for w in range(4):
        wx = X0 + w * win_w
        n = 26 if w == 2 else 7
        for _ in range(n):
            if w == 2:
                x = wx + win_w * 0.35 + rnd.uniform(0, win_w * 0.3)
            else:
                x = wx + rnd.uniform(8, win_w - 8)
            ticks.append(f"M{x:.1f} {TY1}v-8")
        parts.append(f'<path d="M{wx + 3:.0f} {TY1 + 3}v-16M{wx + win_w - 3:.0f} {TY1 + 3}v-16" stroke="{GRID}" stroke-width="1.5"/>')
        hx = wx + 12
        parts.append(f'<g class="h{w}"><rect x="{hx:.0f}" y="{TY0}" width="118" height="24" rx="3" fill="{BG}" stroke="{TRACE}"/>'
                     f'<text x="{hx + 8:.0f}" y="{TY0 + 16}" font-size="12" fill="{INK}">{hashes[w][:12]}</text></g>')
        if w:
            parts.append(f'<path class="h{w}" d="M{wx - win_w + 130:.0f} {TY0 + 12}H{hx:.0f}" stroke="{TRACE}" stroke-width="1.5"/>')
    burst_x = X0 + 2 * win_w + win_w * 0.35
    body = (f'<path d="{"".join(ticks)}" stroke="{TRACE}" stroke-width="1.2"/>' + "".join(parts) +
            f'<g class="bf"><text x="{burst_x:.0f}" y="{TY1 - 14}" font-size="12" fill="{AMBER}">AUTH_FAILURE burst → risk ↑</text></g>')
    css = "".join(lit_class(f"h{w}", X0 + w * win_w + 12) for w in range(4)) + lit_class("bf", burst_x)
    return strip("CH3", "LEDGER", "CH3 ledger: Sentinel Vault",
                 "Authentication events grouped in fixed windows (30 seconds in the current code). Each window's SHA-256 hash includes the previous one, and each window hash is anchored to a Solidity contract. A burst of failed logins raises the rule-based user risk score. Team project.",
                 body, css,
                 "fixed windows (30 s in code) · SHA-256 chained · each hash anchored via LogVault.sol")


def ch4_url():
    url = "login-verify.secure-update.example/@acct"
    step = 12.5
    parts = []
    for i, ch in enumerate(url):
        x = X0 + i * step
        suspicious = ch in "@-." or ch.isdigit()
        h = 34 if ch == "@" else 22 if suspicious else 6 + ord(ch) % 5
        col = AMBER if suspicious else TRACE
        cls = f' class="c{i}"' if suspicious else ""
        parts.append(f'<rect{cls} x="{x:.1f}" y="{TY1 - 18 - h}" width="{step - 3}" height="{h}" fill="{col}"/>')
        parts.append(f'<text x="{x + 1:.1f}" y="{TY1 - 4}" font-size="12" fill="{INK if not suspicious else AMBER}">{ch}</text>')
    flagged = [i for i, c in enumerate(url) if c in "@-." or c.isdigit()]
    css = "".join(lit_class(f"c{i}", X0 + i * step) for i in flagged)
    # risk gauge on the right
    gx, gy, r = 790, 58, 40
    def pt(v, rr=r):
        a = math.pi * (1 - v / 100)
        return gx + rr * math.cos(a), gy - rr * math.sin(a)
    arcs = ""
    for lo, hi, col in ((0, 40, TRACE), (40, 70, "#c9c27a"), (70, 100, AMBER)):
        (ax, ay), (bx, by) = pt(lo), pt(hi)
        arcs += f'<path d="M{ax:.1f} {ay:.1f}A{r} {r} 0 0 1 {bx:.1f} {by:.1f}" fill="none" stroke="{col}" stroke-width="7"/>'
    nx, ny = pt(86, r - 10)   # resting state = final reading (what reduced-motion users see)
    p_end = pct(X0 + len(url) * step)
    css += (f".nd{{transform-origin:{gx}px {gy}px;animation:nd {SWEEP_S}s ease-out infinite}}"
            f"@keyframes nd{{0%,{p_end}%{{transform:rotate(-140deg)}}{min(p_end + 6, 96)}%,97%{{transform:rotate(0deg)}}100%{{transform:rotate(-140deg)}}}}")
    body = ("".join(parts) + arcs +
            f'<path class="nd" d="M{gx} {gy}L{nx:.1f} {ny:.1f}" stroke="{INK}" stroke-width="2.5" stroke-linecap="round"/>'
            f'<circle cx="{gx}" cy="{gy}" r="3.5" fill="{INK}"/>'
            f'<text x="{gx - 44}" y="{TY0 + 2}" font-size="12" fill="{DIM}">risk 0–100</text>')
    return strip("CH4", "URL", "CH4 URL: LinkPulse",
                 "An illustrative URL on the reserved .example domain is scanned character by character. Suspicious characters light up and the risk gauge moves into the high zone. Team project: a 23-feature Random Forest with a reported 99.52% accuracy on a hostname-grouped PhiUSIIL holdout.",
                 body, css,
                 "23 URL features · Random Forest · reported 99.52% acc. on a PhiUSIIL holdout")


def top():
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} 32" width="{W}" height="32" role="img" aria-labelledby="t d">
<title id="t">Trigger sweep</title><desc id="d">Oscilloscope bezel: trigger when signal is greater than noise, four channels, 12 seconds per sweep.</desc>
<style>.run{{animation:run 1.2s steps(1) infinite}}@keyframes run{{50%{{opacity:.2}}}}@media (prefers-reduced-motion: reduce){{.run{{animation:none}}}}</style>
<rect width="{W}" height="32" rx="8" fill="{LABEL_BG}"/>
<g font-family="{MONO}" font-size="13">
  <circle class="run" cx="18" cy="16" r="5" fill="{TRACE}"/>
  <text x="32" y="21" fill="{TRACE}" font-weight="700">RUN</text>
  <text x="{X0}" y="21" fill="{INK}">TRIG: signal &gt; noise</text>
  <text x="420" y="21" fill="{DIM}">CH1–CH4</text>
  <text x="{W - 16}" y="21" fill="{AMBER}" text-anchor="end">12 s/sweep</text>
</g>
</svg>
'''


if __name__ == "__main__":
    files = {
        "scope-top.svg": top(),
        "scope-ch1-sonar.svg": ch1_sonar(),
        "scope-ch2-acoustic.svg": ch2_acoustic(),
        "scope-ch3-ledger.svg": ch3_ledger(),
        "scope-ch4-url.svg": ch4_url(),
    }
    for name, svg in files.items():
        with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="\n") as f:
            f.write(svg)
        print(f"{name:28s} {len(svg.encode()):6d} bytes")
