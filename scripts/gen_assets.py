#!/usr/bin/env python3
"""Generate the black geometric SVG assets for the profile README.

Edit the CONFIG block, then run:  python3 scripts/gen_assets.py
Output goes to ./assets/. Static renderers show the final state of every
animation, so the images still read correctly when animation is disabled.
"""
import math
import os
import textwrap
from xml.sax.saxutils import escape

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")

# ----------------------------------------------------------------------------
# CONFIG - edit freely
# ----------------------------------------------------------------------------
HANDLE = "QDeinmaar"
NAME = "ARGON"

ROLE = "cs engineering student"
MOTTO = "i like problems."
# Argon2id(FOOTER, salt="blackhole", t=3, m=64 MiB, p=4)
ARGON2 = "$argon2id$v=19$m=65536,t=3,p=4$YmxhY2tob2xl$gQ0JdzQixLnlw1y+kcBF+66b27pxDpyZ6ZfYOqNPPFE"
# affine cipher puzzle (the solution is deliberately not stored here)
PUZZLE = "KPKXW DJSOY RQJK CI NEIT S BXQDJKU FQDQZW RSI IQJPKZ WKT"
FOCUS = "reverse engineering  /  cryptography  /  offensive security"

NOW_LINES = [
    ("learning", "reverse engineering, applied cryptography"),
    ("building", "AI_Rev_agent, EDR"),
    ("playing", "CTFs, then writing up every one of them"),
    ("hunting", "hard problems"),
]

PROJECTS = [
    {
        "file": "project-st4f1t.svg",
        "name": "ST4F1T_CTF",
        "tags": ["crypto", "ctf", "writeup"],
        "desc": "Post-event crypto writeup. Dead ends included: leetspeak, ROT, "
                "Caesar. Then a many-to-one hint from repeated letters, an "
                "affine cipher, and a brute-forced key.",
        "link": "github.com/QDeinmaar/ST4F1T_CTF",
    },
    {
        "file": "project-aes.svg",
        "name": "aes-gcm-256",
        "tags": ["crypto", "c", "aes-gcm"],
        "desc": "Encrypt and decrypt tool built around AES-256-GCM, "
                "written in C.",
        "link": "github.com/QDeinmaar/Simple-encryption-decryption-aes-gcm-256-code",
    },
    {
        "file": "project-ai-rev-agent.svg",
        "name": "AI_Rev_agent",
        "tags": ["reverse-engineering", "ai-agent"],
        "desc": "An AI agent for reverse engineering work.",
        "link": "github.com/QDeinmaar/AI_Rev_agent",
    },
    {
        "file": "project-edr.svg",
        "name": "EDR",
        "tags": ["security", "detection"],
        "desc": "An endpoint detection and response project.",
        "link": "github.com/QDeinmaar/EDR",
    },
]

STACK = [
    ("langs", "c, c++, python, java, javascript, php, html, css"),
    ("web", "node.js, next.js, laravel, sqlite"),
    ("re/sec", "ghidra, gdb, x64dbg, wireshark, burp suite, cyberchef"),
]

FOOTER = "break it. understand it. secure it."

# ----------------------------------------------------------------------------
# Theme
# ----------------------------------------------------------------------------
BG = "#000000"
EDGE = "#262626"
WHITE = "#f5f5f5"
TEXT = "#c4c4c4"
DIM = "#7a7a7a"
SANS = "-apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Consolas, 'Liberation Mono', Menlo, monospace"


def esc(s):
    return escape(s, {'"': "&quot;"})


def svg(w, h, label, body):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)}">
<style>
  text {{ font-family: {SANS}; font-size: 14px; fill: {TEXT}; }}
  .m {{ font-family: {MONO}; font-size: 12px; fill: {DIM}; }}
  .w {{ fill: {WHITE}; }}
  .h {{ fill: {WHITE}; font-size: 12px; letter-spacing: 5px; }}
</style>
<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" fill="{BG}" stroke="{EDGE}"/>
<path d="M1 13V1h12M{w-13} {h-1}h12v-12" fill="none" stroke="{WHITE}"/>
{body}
</svg>
"""


def heading(title):
    return (f'<path d="M24 31l6-11 6 11z" fill="none" stroke="{WHITE}"/>'
            f'<text x="48" y="30" class="h">{esc(title)}</text>')


# ----------------------------------------------------------------------------
# Wireframe solids
# ----------------------------------------------------------------------------
P = (1 + 5 ** 0.5) / 2
SOLIDS = {
    "tetra": [(1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)],
    "cube": [(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)],
    "octa": [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)],
    "icosa": [v for a in (-1, 1) for b in (-P, P)
              for v in ((0, a, b), (a, b, 0), (b, 0, a))],
}


def solid(kind, cx, cy, r, dur=24, opacity=1.0):
    """Rotating wireframe: 3D frames are precomputed and morphed with SMIL."""
    pts = SOLIDS[kind]
    pairs = [(i, j) for i in range(len(pts)) for j in range(i + 1, len(pts))]
    short = min(math.dist(pts[i], pts[j]) for i, j in pairs)
    edges = [(i, j) for i, j in pairs if math.dist(pts[i], pts[j]) < short + 0.01]
    k = r / math.hypot(*pts[0])

    def frame(a):
        out = []
        for x, y, z in pts:
            x, z = x * math.cos(a) + z * math.sin(a), z * math.cos(a) - x * math.sin(a)
            y, z = y * math.cos(0.45) - z * math.sin(0.45), y * math.sin(0.45) + z * math.cos(0.45)
            out.append((cx + k * x, cy + k * y))
        return "".join(f"M{out[i][0]:.1f} {out[i][1]:.1f}L{out[j][0]:.1f} {out[j][1]:.1f}"
                       for i, j in edges)

    frames = [frame(0.35 + 2 * math.pi * n / 72) for n in range(73)]
    return (f'<path d="{frames[0]}" fill="none" stroke="{WHITE}" stroke-width="1" '
            f'stroke-linecap="round" opacity="{opacity}">'
            f'<animate attributeName="d" dur="{dur}s" repeatCount="indefinite" '
            f'values="{";".join(frames)}"/></path>')


# ----------------------------------------------------------------------------
# Assets
# ----------------------------------------------------------------------------
def black_hole(cx, cy, r):
    """Event horizon, lensed halo and a tilted accretion disk."""
    def ring(rx, ry, i, half=None):
        o = max(0.12, 0.95 - i * 0.075)
        dash = f"{40 + i * 9} {5 + i % 4 * 3}"
        d = (f"M{cx-rx} {cy}A{rx} {ry} 0 0 0 {cx+rx} {cy}" if half else
             f"M{cx-rx} {cy}A{rx} {ry} 0 1 1 {cx+rx} {cy}A{rx} {ry} 0 1 1 {cx-rx} {cy}")
        return (f'<path d="{d}" fill="none" stroke="{WHITE}" opacity="{o:.2f}" '
                f'stroke-dasharray="{dash}"><animate attributeName="stroke-dashoffset" '
                f'from="{(45 + i * 9 + i % 4 * 3) * 4}" to="0" dur="{9 + i}s" '
                f'repeatCount="indefinite"/></path>')

    out = []
    # lensed light bent over and under the horizon
    for i in range(7):
        out.append(ring(r + 7 + i * 6, r + 7 + i * 5, i + 2))
    # back of the disk, then the horizon hides what is behind it
    for i in range(10):
        out.append(ring(r * 1.5 + i * 9, 5 + i * 3.2, i))
    out.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{BG}"/>')
    out.append(f'<circle cx="{cx}" cy="{cy}" r="{r+1.5}" fill="none" stroke="{WHITE}" stroke-width="2.5"/>')
    # front of the disk passes before the horizon
    for i in range(10):
        out.append(ring(r * 1.5 + i * 9, 5 + i * 3.2, i, half=True))
    return "".join(out)


def header():
    w, h = 880, 340
    b = [black_hole(660, 156, 66)]
    b.append(f'<text x="48" y="76" class="m">$argon2id$ / {esc(HANDLE)}</text>')
    b.append(f'<text x="44" y="154" class="w" style="font-size:72px;font-weight:200" letter-spacing="18">{esc(NAME)}</text>')
    b.append(f'<path d="M48 178h360" stroke="{EDGE}"/><path d="M48 178h64" stroke="{WHITE}"/>')
    b.append(f'<text x="48" y="208" class="w" style="font-size:18px">{esc(MOTTO)}</text>')
    b.append(f'<text x="48" y="234">{esc(ROLE)}</text>')
    b.append(f'<text x="48" y="256" class="m">{esc(FOCUS)}</text>')
    b.append(f'<path d="M24 296h{w-48}" stroke="{EDGE}"/>')
    b.append(f'<text x="{w/2}" y="320" text-anchor="middle" class="m" style="font-size:11px">{esc(ARGON2)}</text>')
    return svg(w, h, f"{NAME}, {ROLE}", "".join(b))


def puzzle():
    w, h = 880, 164
    b = [heading("OPEN PROBLEM"),
         f'<text x="{w/2}" y="82" text-anchor="middle" class="m" style="font-size:16px;fill:{WHITE}">{esc(PUZZLE)}</text>',
         f'<path d="M24 108h{w-48}" stroke="{EDGE}"/>',
         f'<text x="24" y="138">An old cipher, two small keys, 26 letters. Can you pull the message back out of the black hole?</text>']
    return svg(w, h, "open problem", "".join(b))


def now():
    w, h = 880, 72 + 30 * len(NOW_LINES)
    b = [heading("NOW")]
    for i, (k, v) in enumerate(NOW_LINES):
        y = 70 + 30 * i
        b.append(f'<path d="M30 {y-9}l4 4-4 4-4-4z" fill="{WHITE}"/>')
        b.append(f'<text x="48" y="{y}" class="m">{esc(k)}</text><text x="148" y="{y}">{esc(v)}</text>')
    return svg(w, h, "now", "".join(b))


def project(p, idx):
    w = 432
    max_lines = max(len(textwrap.wrap(q["desc"], 44)) for q in PROJECTS)
    h = 138 + 20 * max_lines
    kind = list(SOLIDS)[idx % len(SOLIDS)]
    b = [solid(kind, w - 48, 48, 28, 18 + 3 * idx),
         f'<text x="24" y="46" class="w" style="font-size:20px">{esc(p["name"])}</text>',
         f'<text x="24" y="70" class="m">{esc(" / ".join(p["tags"]))}</text>']
    for n, line in enumerate(textwrap.wrap(p["desc"], 44)):
        b.append(f'<text x="24" y="{108 + 20 * n}">{esc(line)}</text>')
    link = p["link"] if len(p["link"]) <= 50 else p["link"][:47] + "..."
    b.append(f'<path d="M24 {h-40}h{w-48}" stroke="{EDGE}"/>')
    b.append(f'<text x="24" y="{h-18}" class="m" style="font-size:11px">{esc(link)}</text>')
    return svg(w, h, p["name"], "".join(b))


def stack():
    w, h = 880, 72 + 30 * len(STACK)
    b = [heading("STACK")]
    for i, (k, v) in enumerate(STACK):
        y = 70 + 30 * i
        b.append(f'<path d="M30 {y-9}l4 4-4 4-4-4z" fill="{WHITE}"/>')
        b.append(f'<text x="48" y="{y}" class="m">{esc(k)}</text>')
        b.append(f'<text x="148" y="{y}">{esc(v.replace(", ", "  ·  "))}</text>')
    return svg(w, h, "stack", "".join(b))


def log(entries=None):
    """entries: list of (sha, repo, message, age)"""
    w = 880
    entries = (entries or [("-------", HANDLE, "waiting for the first daily refresh", "")])[:8]
    h = 70 + 26 * len(entries)
    b = [heading("LOG")]
    for i, (sha, repo, msg, age) in enumerate(entries):
        y = 68 + 26 * i
        repo = repo.split("/")[-1][:22]
        msg = msg if len(msg) <= 52 else msg[:49] + "..."
        b.append(f'<text x="24" y="{y}" class="m">{esc(sha)}</text>'
                 f'<text x="100" y="{y}" class="m" style="fill:{WHITE}">{esc(repo)}</text>'
                 f'<text x="280" y="{y}">{esc(msg)}</text>'
                 f'<text x="{w-24}" y="{y}" text-anchor="end" class="m">{esc(age)}</text>')
    return svg(w, h, "latest commits", "".join(b))


def footer():
    """A gravity well drawn as a bent wireframe grid."""
    w, h = 880, 200

    def pt(x, z):
        depth = 1 / (1 + z * 0.22)
        well = 112 * math.exp(-((x / 1.5) ** 2 + ((z - 3) / 1.3) ** 2))
        return f"{w/2 + x * 80 * depth:.1f} {8 + 132 * depth + well * depth:.1f}"

    lines = []
    for z in range(0, 9):
        lines.append("M" + "L".join(pt(x / 4, z) for x in range(-32, 33)))
    for x in range(-8, 9):
        lines.append("M" + "L".join(pt(x, z / 4) for z in range(0, 33)))
    b = [f'<path d="{"".join(lines)}" fill="none" stroke="{WHITE}" opacity="0.28"/>',
         f'<text x="{w/2}" y="184" text-anchor="middle" class="m" letter-spacing="3">{esc(FOOTER)}</text>']
    return svg(w, h, FOOTER, "".join(b))


def write(name, data):
    path = os.path.join(OUT, name)
    with open(path, "w", encoding="utf-8") as f:
        f.write(data)
    print("wrote", os.path.normpath(path))


def main(entries=None, only_log=False):
    os.makedirs(OUT, exist_ok=True)
    if only_log:
        write("log.svg", log(entries))
        return
    write("header.svg", header())
    write("now.svg", now())
    for i, p in enumerate(PROJECTS):
        write(p["file"], project(p, i))
    write("puzzle.svg", puzzle())
    write("stack.svg", stack())
    write("log.svg", log(entries))
    write("footer.svg", footer())


if __name__ == "__main__":
    main()
