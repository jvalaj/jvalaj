#!/usr/bin/env python3
"""Builds the white bento cards for the GitHub profile README.

Run:  python3 scripts/build.py
Needs: `gh` logged in locally, or GH_TOKEN / GITHUB_TOKEN in CI. Pillow for icons.
Writes SVGs into assets/cards/.
"""
import base64, io, json, os, subprocess, urllib.request
from datetime import date
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
ICONS = ROOT / "assets" / "icons"
OUT = ROOT / "assets" / "cards"
OUT.mkdir(parents=True, exist_ok=True)
USER = "jvalaj"

# ---- theme (jvalaj.com bento + No More Scroll dashboard) -------------------
INK, MUTE, SOFT, GRID, FAINT, PAPER = "#111111", "#8a8a8a", "#c8c8c8", "#e6e6e6", "#f5f5f7", "#ffffff"
UP = "#2e9e62"
SF = "-apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Segoe UI', 'Helvetica Neue', Helvetica, Arial, sans-serif"
MONO = "'SF Mono', ui-monospace, Menlo, Consolas, monospace"
M = 7  # transparent margin around every card, so the shadow has room
R = 28  # card corner radius


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def card(w, h, body, defs="", bg=PAPER):
    """A white bento box: rounded, hairline border, soft shadow."""
    cw, ch = w - 2 * M, h - 2 * M
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="{SF}">
<defs>
<filter id="sh" x="-10%" y="-10%" width="120%" height="130%"><feDropShadow dx="0" dy="2" stdDeviation="2.5" flood-color="#000" flood-opacity="0.07"/></filter>
<clipPath id="cc"><rect x="{M}" y="{M}" width="{cw}" height="{ch}" rx="{R}"/></clipPath>
{defs}
</defs>
<rect x="{M}" y="{M}" width="{cw}" height="{ch}" rx="{R}" fill="{bg}" filter="url(#sh)"/>
<g clip-path="url(#cc)">{body}</g>
<rect x="{M + .5}" y="{M + .5}" width="{cw - 1}" height="{ch - 1}" rx="{R}" fill="none" stroke="#ececec"/>
</svg>"""


def write(name, svg):
    (OUT / name).write_text(svg)
    print("wrote", name)


# ---- icons -----------------------------------------------------------------
def icon_b64(name, tile=None, pad=0.0):
    """Load an icon, crop transparent padding, optionally sit it on a solid tile."""
    im = Image.open(ICONS / f"{name}.png").convert("RGBA")
    bbox = im.getchannel("A").point(lambda a: 255 if a > 8 else 0).getbbox()
    if bbox:
        im = im.crop(bbox)
    if tile:
        side = int(max(im.size) / (1 - 2 * pad))
        base = Image.new("RGBA", (side, side), tile)
        base.paste(im, ((side - im.width) // 2, (side - im.height) // 2), im)
        im = base
    im = im.resize((160, 160), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def app_icon(x, y, size, href, key):
    r = size * 0.225  # iOS squircle-ish
    return (f'<clipPath id="ic{key}"><rect x="{x}" y="{y}" width="{size}" height="{size}" rx="{r}"/></clipPath>'
            f'<image href="{href}" x="{x}" y="{y}" width="{size}" height="{size}" clip-path="url(#ic{key})" preserveAspectRatio="xMidYMid slice"/>'
            f'<rect x="{x + .5}" y="{y + .5}" width="{size - 1}" height="{size - 1}" rx="{r}" fill="none" stroke="#000" stroke-opacity="0.08"/>')


# ---- data ------------------------------------------------------------------
def gh_graphql(query):
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if token:
        req = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": query}).encode(),
                                     {"Authorization": f"bearer {token}", "Content-Type": "application/json"})
        return json.load(urllib.request.urlopen(req))["data"]
    out = subprocess.run(["gh", "api", "graphql", "-f", f"query={query}"], capture_output=True, text=True, check=True)
    return json.loads(out.stdout)["data"]


def fetch_stats():
    u = gh_graphql(f"""{{user(login:"{USER}"){{
      followers{{totalCount}}
      repositories(first:100, ownerAffiliations:OWNER, privacy:PUBLIC){{totalCount nodes{{stargazerCount primaryLanguage{{name}}}}}}
      contributionsCollection{{contributionCalendar{{totalContributions weeks{{contributionDays{{contributionCount}}}}}}}}
    }}}}""")["user"]
    repos = u["repositories"]["nodes"]
    langs = {}
    for r in repos:
        if r["primaryLanguage"]:
            n = r["primaryLanguage"]["name"]
            langs[n] = langs.get(n, 0) + 1
    cal = u["contributionsCollection"]["contributionCalendar"]
    weeks = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in cal["weeks"]]
    return dict(followers=u["followers"]["totalCount"], repos=u["repositories"]["totalCount"],
                stars=sum(r["stargazerCount"] for r in repos), contribs=cal["totalContributions"],
                weeks=weeks, langs=sorted(langs.items(), key=lambda kv: -kv[1]))


# ---- cards -----------------------------------------------------------------
def hero():
    w, h = 860, 330
    defs = """<linearGradient id="blob" x1="0" y1="0" x2="0.4" y2="1">
<stop offset="0" stop-color="#f9d64a"/><stop offset="0.45" stop-color="#f6b53b"/><stop offset="0.75" stop-color="#f17a3d"/><stop offset="1" stop-color="#ec4f4a"/></linearGradient>
<filter id="soft"><feGaussianBlur stdDeviation="2"/></filter>"""
    blob = ('<path transform="translate(300,0)" filter="url(#soft)" fill="url(#blob)" d="M470 40 C 540 40, 560 120, 540 200 C 525 260, 470 300, 410 300'
            ' C 350 300, 315 250, 335 205 C 352 168, 400 170, 418 140 C 436 110, 400 40, 470 40 Z"/>')
    body = f"""{blob}
<text x="44" y="104" font-size="40" font-weight="600" letter-spacing="-1.2" fill="{INK}">Jvalaj <tspan fill="#9a9a9a" font-weight="400">is a</tspan></text>
<text x="44" y="152" font-size="40" font-weight="600" letter-spacing="-1.2" fill="{INK}">designer <tspan fill="#9a9a9a" font-weight="400">&amp;</tspan></text>
<text x="44" y="200" font-size="40" font-weight="600" letter-spacing="-1.2" fill="{INK}">engineer</text>
<rect x="44" y="208" width="162" height="3" rx="1.5" fill="{INK}" opacity="0.85"/>
<text x="44" y="262" font-size="16" fill="#555">i design, code and own products</text>
<text x="44" y="290" font-size="16" fill="{MUTE}">stay hungry, stay curious.</text>"""
    write("hero.svg", card(w, h, body, defs))


def experience():
    w, h = 340, 330
    tiles = [("Apple", "#000000", "#ffffff"), ("Delta Air Lines", "#0b1b4d", "#ffffff"),
             ("Nucor", "#103a2c", "#ffffff"), ("USF", "#f4f2c8", "#006747")]
    tw, th, gap = 126, 82, 12
    x0, y0 = (w - 2 * tw - gap) / 2, M + 70
    parts = [f'<text x="{M + 22}" y="{M + 40}" font-size="13" fill="#555">Software Engineer Intern @</text>',
             f'<text x="{w - M - 22}" y="{M + 40}" font-size="10" letter-spacing="1.6" fill="{SOFT}" text-anchor="end">EXPERIENCE</text>']
    for i, (name, bg, fg) in enumerate(tiles):
        x = x0 + (i % 2) * (tw + gap)
        y = y0 + (i // 2) * (th + gap + 22)
        size = 17 if len(name) < 8 else 14
        parts.append(f'<rect x="{x}" y="{y}" width="{tw}" height="{th}" rx="18" fill="{bg}"/>'
                     f'<text x="{x + tw / 2}" y="{y + th / 2 + 6}" font-size="{size}" font-weight="700" fill="{fg}" text-anchor="middle" letter-spacing="-0.3">{esc(name)}</text>'
                     f'<text x="{x + tw / 2}" y="{y + th + 18}" font-size="12" fill="#666" text-anchor="middle">{esc(name)}</text>')
    write("experience.svg", card(w, h, "".join(parts)))


def stats(s):
    """No More Scroll dashboard look, split into tiles so each one stays readable on a phone."""
    kpis = [("kpi-contribs", "Contributions", f"{s['contribs']:,}"), ("kpi-repos", "Repos", str(s["repos"])),
            ("kpi-stars", "Stars", str(s["stars"])), ("kpi-followers", "Followers", str(s["followers"]))]
    # one strip, 4 numbers in a row; it shrinks as a whole on phones instead of stacking
    w, h = 640, 112
    cw = (w - 2 * M) / 4
    body = ""
    for i, (_, k, v) in enumerate(kpis):
        x = M + i * cw
        if i:
            body += f'<line x1="{x:.1f}" y1="{M + 18}" x2="{x:.1f}" y2="{h - M - 18}" stroke="{GRID}"/>'
        body += (f'<text x="{x + 18:.1f}" y="{M + 30}" font-size="13" fill="{MUTE}">{esc(k)}</text>'
                 f'<text x="{x + 18:.1f}" y="{M + 70}" font-size="34" font-weight="300" letter-spacing="-0.8" fill="{INK}">{v}</text>')
    write("kpis.svg", card(w, h, body))
    # commits per week: smooth line with a gradient area under it
    w, h = 500, 210
    L, inner = M + 20, w - 2 * M - 40
    weeks = s["weeks"][-52:]
    mx = max(weeks) or 1
    base, top = h - M - 24, M + 52
    p = [f'<text x="{L}" y="{M + 32}" font-size="12" fill="{MUTE}">Commits per week</text>']
    pts = [(L + i * inner / (len(weeks) - 1), base - c / mx * (base - top)) for i, c in enumerate(weeks)]
    d = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"
    for i in range(1, len(pts)):  # catmull-rom -> bezier
        p0, p1, p2 = pts[max(i - 2, 0)], pts[i - 1], pts[i]
        p3 = pts[min(i + 1, len(pts) - 1)]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, min(base, p1[1] + (p2[1] - p0[1]) / 6))
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, min(base, p2[1] - (p3[1] - p1[1]) / 6))
        d += f" C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}"
    p.append(f'<path d="{d} L{pts[-1][0]:.1f},{base} L{pts[0][0]:.1f},{base} Z" fill="url(#area)"/>'
             f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>'
             f'<line x1="{L}" y1="{base}" x2="{L + inner}" y2="{base}" stroke="{GRID}"/>'
             f'<circle cx="{pts[-1][0]:.1f}" cy="{pts[-1][1]:.1f}" r="3.5" fill="{INK}"/>')
    area = f'<linearGradient id="area" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{INK}" stop-opacity="0.22"/><stop offset="1" stop-color="{INK}" stop-opacity="0"/></linearGradient>'
    write("chart.svg", card(w, h, "".join(p), area))
    # languages
    w = 300
    L, inner = M + 20, w - 2 * M - 40
    total = sum(n for _, n in s["langs"]) or 1
    p = [f'<text x="{L}" y="{M + 32}" font-size="12" fill="{MUTE}">Languages</text>']
    for i, (name, n) in enumerate(s["langs"][:4]):
        y = M + 62 + i * 30
        p.append(f'<text x="{L}" y="{y + 4}" font-size="13" fill="{INK}">{esc(name)}</text>'
                 f'<rect x="{L + 86}" y="{y - 4}" width="{inner - 86 - 36}" height="8" rx="4" fill="{FAINT}"/>'
                 f'<rect x="{L + 86}" y="{y - 4}" width="{(inner - 86 - 36) * n / total:.1f}" height="8" rx="4" fill="{INK}"/>'
                 f'<text x="{L + inner}" y="{y + 4}" font-family="{MONO}" font-size="11" fill="{MUTE}" text-anchor="end">{round(100 * n / total)}%</text>')
    write("langs.svg", card(w, h, "".join(p)))


APPS = [
    # icon file, icon kwargs, name, subtitle, button, link
    ("wisprlow", {}, "Wispr Low", "Open-source alternative to Wispr Flow", "GET", "https://github.com/jvalaj"),
    ("nomorescroll", {}, "No More Scroll", "Quit doomscrolling", "GET", "https://no-more-scroll.vercel.app"),
    ("traceui", {"tile": "#ffffff", "pad": 0.14}, "TraceUI", "Turn your website into ads", "GET", "https://traceui.app"),
    ("stick", {}, "Stick", "Liquid glass sticky notes for Mac", "GET", "https://github.com/jvalaj/stick"),
    ("grid", {}, "Grid", "Make flowcharts with AI", "GET", "https://trygrid.app"),
    ("accentum", {}, "Accentum", "ANC toggle for Sennheiser headphones", "GET", "https://github.com/jvalaj/sennheiser-mac"),
    ("nav", {}, "Nav", "OpenClaw alternative (DIY)", "GET", "https://getnav.app"),
    ("vschat", {}, "VS Chat", "Chat inside VS Code", "GET", "https://marketplace.visualstudio.com/items?itemName=JvalajPandey.vschatt"),
    ("dontstopclaude", {}, "Don't Stop Claude", "Claude keeps going with lid closed", "GET", "https://github.com/jvalaj/dontstopclaude"),
]

# drawn icons for apps without an icon file: (tile color, svg glyph in a 56x56 box)
GLYPHS = {
    # key: (tile fill, extra defs, glyph) drawn in a 56x56 box
    "vschat": ("url(#vs-bg)",
        '<linearGradient id="vs-bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4aa3ff"/><stop offset="1" stop-color="#1259d6"/></linearGradient>'
        '<linearGradient id="vs-bub" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#e4ecfa"/></linearGradient>',
        # speech bubble with a tail, code brackets inside
        '<path d="M14 15 h28 a6 6 0 0 1 6 6 v14 a6 6 0 0 1 -6 6 h-15 l-7 6.5 v-6.5 h-6 a6 6 0 0 1 -6 -6 v-14 a6 6 0 0 1 6 -6 z" fill="url(#vs-bub)"/>'
        '<path d="M22.5 23.5 l-4.5 4.5 l4.5 4.5 M33.5 23.5 l4.5 4.5 l-4.5 4.5 M30 21.5 l-4 13" fill="none" stroke="#1a66e0" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>'),
    "accentum": ("url(#ac-bg)",
        '<linearGradient id="ac-bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3a3a3e"/><stop offset="1" stop-color="#0c0c0e"/></linearGradient>'
        '<linearGradient id="ac-cup" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f4f4f6"/><stop offset="1" stop-color="#b9bcc4"/></linearGradient>',
        # headband, ear cups with cushions, a small sound wave
        '<path d="M14 32 v-4 a14 14 0 0 1 28 0 v4" fill="none" stroke="#d9dbe0" stroke-width="3.4" stroke-linecap="round"/>'
        '<rect x="10" y="28.5" width="10.5" height="16" rx="5" fill="url(#ac-cup)"/><rect x="35.5" y="28.5" width="10.5" height="16" rx="5" fill="url(#ac-cup)"/>'
        '<rect x="18.5" y="31" width="3" height="11" rx="1.5" fill="#6b6e76"/><rect x="34.5" y="31" width="3" height="11" rx="1.5" fill="#6b6e76"/>'
        '<path d="M25.5 33 v6 M28 30.5 v11 M30.5 33 v6" stroke="#4cd6a0" stroke-width="2" stroke-linecap="round"/>'),
    "dontstopclaude": ("#d97757", "", '<path d="M28 13 v30 M13 28 h30 M17.5 17.5 l21 21 M38.5 17.5 l-21 21" stroke="#fff" stroke-width="3.6" stroke-linecap="round"/>'),
}


def button(x, y, label, w=62):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="24" rx="12" fill="#eef0f3"/>'
            f'<text x="{x + w / 2}" y="{y + 16.5}" font-size="12.5" font-weight="700" fill="#0a7cff" text-anchor="middle">{label}</text>')


def sub_lines(sub, width=27):
    lines, cur = [], ""
    for word in sub.split():
        if cur and len(cur) + 1 + len(word) > width:
            lines.append(cur); cur = word
        else:
            cur = f"{cur} {word}".strip()
    lines.append(cur)
    return "".join(f'<text x="94" y="{54 + i * 15}" font-size="12.5" fill="{MUTE}">{esc(l)}</text>' for i, l in enumerate(lines[:2]))


def store():
    """Mac App Store grid: a white section with a big title, then 3-across app rows."""
    write("store-header.svg", f"""<svg xmlns="http://www.w3.org/2000/svg" width="280" height="56" viewBox="0 0 280 56" font-family="{SF}">
<text x="16" y="40" font-size="28" font-weight="700" letter-spacing="-0.6" fill="{INK}">Apps</text>
</svg>""")
    w, h = 280, 118
    for key, kw, name, sub, btn, _ in APPS:
        if key in GLYPHS:
            tile, gdefs, glyph = GLYPHS[key]
            ic = (f'<defs>{gdefs}</defs><g transform="translate(16,22) scale(1.143)"><rect width="56" height="56" rx="12.6" fill="{tile}"/>'
                  f'<rect x=".5" y=".5" width="55" height="55" rx="12.3" fill="none" stroke="#fff" stroke-opacity="0.18"/>{glyph}</g>')
        else:
            ic = app_icon(16, 22, 64, icon_b64(key, **kw), key)
        write(f"app-{key}.svg", f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="{SF}">
<rect width="{w}" height="{h}" fill="#fff"/>
{ic}
<text x="94" y="36" font-size="15" font-weight="600" fill="{INK}">{esc(name)}</text>
{sub_lines(sub)}
{button(94, 78, btn)}
<line x1="94" y1="{h - .5}" x2="{w - 8}" y2="{h - .5}" stroke="{GRID}"/>
</svg>""")


def heading(name, title, sub):
    w, h = 860, 64
    write(name, f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="{SF}">
<text x="{M + 6}" y="34" font-size="24" font-weight="700" letter-spacing="-0.5" fill="{INK}">{esc(title)}</text>
<text x="{M + 6}" y="54" font-size="13" fill="{MUTE}">{esc(sub)}</text>
<style>@media (prefers-color-scheme: dark) {{ text:first-of-type {{ fill: #f0f0f0 }} }}</style>
</svg>""")


if __name__ == "__main__":
    hero()
    stats(fetch_stats())
    store()
