"""Builds the animated SVG cards for the GitHub profile README.

Clean, professional style: deep navy panels, one cyan accent, Inter + JetBrains Mono.
Each card is a self-contained SVG (CSS animations + embedded, subset fonts), so it
renders inside a GitHub README where scripts and external CSS are not allowed.

Run:  python3 scripts/build_cards.py           -> writes cards/*.svg
      STATIC=1 OUT_DIR=/tmp/x python3 ...      -> final frame only, for previews
"""
import base64
import io
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "scripts" / "assets"
OUT = Path(os.environ.get("OUT_DIR", ROOT / "cards"))
STATIC = os.environ.get("STATIC") == "1"

BG = "#0a0a0b"
TILE = "#151518"
PANEL = "#1d1d21"
LINE = "#26262b"
TEXT = "#f4f4f5"
SUB = "#a1a1aa"
DIM = "#71717a"
ACCENT = "#60a5fa"
GREEN = "#4ade80"
AMBER = "#fbbf24"
VIOLET = "#a78bfa"
PINK = "#f472b6"
CYAN = "#22d3ee"

CHARS = "".join(chr(c) for c in range(32, 127)) + "·•→–’“”…"


def font_b64(name):
    path = ASSETS / name
    try:
        from fontTools import subset
        from fontTools.ttLib import TTFont
        f = TTFont(path)
        s = subset.Subsetter()
        s.populate(text=CHARS)
        s.subset(f)
        f.flavor = "woff2"
        buf = io.BytesIO()
        f.save(buf)
        data = buf.getvalue()
    except Exception:
        data = path.read_bytes()
    return base64.b64encode(data).decode()


FONT_CSS = (
    f"@font-face{{font-family:'I';font-weight:400;src:url(data:font/woff2;base64,{font_b64('inter-400.woff2')}) format('woff2')}}"
    f"@font-face{{font-family:'I';font-weight:600;src:url(data:font/woff2;base64,{font_b64('inter-600.woff2')}) format('woff2')}}"
    f"@font-face{{font-family:'I';font-weight:800;src:url(data:font/woff2;base64,{font_b64('inter-800.woff2')}) format('woff2')}}"
    f"@font-face{{font-family:'M';font-weight:500;src:url(data:font/woff2;base64,{font_b64('mono-500.woff2')}) format('woff2')}}"
    "text{font-family:'I',Segoe UI,Helvetica,Arial,sans-serif}.m{font-family:'M',Consolas,monospace}"
)

BASE_CSS = """
@keyframes up{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
@keyframes grow{from{transform:scaleY(0)}to{transform:scaleY(1)}}
@keyframes pulse{0%,100%{opacity:1}50%{opacity:.35}}
@keyframes drift{0%,100%{transform:translate(0,0)}50%{transform:translate(8px,-5px)}}
.up{opacity:0;animation:up .7s cubic-bezier(.2,.7,.2,1) forwards}
.bar{transform:scaleY(0);animation:grow 1.1s cubic-bezier(.2,.7,.2,1) forwards}
.pulse{animation:pulse 1.6s ease-in-out infinite}
.drift{animation:drift 10s ease-in-out infinite}
@media (prefers-reduced-motion: reduce){.up,.bar{animation:none;opacity:1;transform:none}.pulse,.drift{animation:none}}
"""
STATIC_CSS = ".up,.bar,.pulse,.drift{animation:none!important;opacity:1!important;transform:none!important}"


def svg(w, h, body):
    css = FONT_CSS + BASE_CSS + (STATIC_CSS if STATIC else "")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            f'<style>{css}</style>{body}</svg>')


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def wrap(txt, maxc):
    lines, cur = [], ""
    for w in txt.split():
        if len(cur) + len(w) + 1 > maxc and cur:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    lines.append(cur)
    return lines


def text_block(txt, x, y, maxc, size=17, color=SUB, lh=26, weight=400):
    return "".join(f'<text x="{x}" y="{y + i * lh}" font-size="{size}" font-weight="{weight}" fill="{color}">{esc(l)}</text>'
                   for i, l in enumerate(wrap(txt, maxc)))


def label(txt, x, y, color=DIM):
    return f'<text x="{x}" y="{y}" font-size="13" font-weight="600" fill="{color}" letter-spacing="1.6">{esc(txt.upper())}</text>'


def chip(txt, x, y, color=TEXT):
    w = int(len(txt) * 8.4) + 26
    return (f'<rect x="{x}" y="{y}" width="{w}" height="30" rx="15" fill="{PANEL}"/>'
            f'<text x="{x + w / 2}" y="{y + 20}" font-size="14" font-weight="600" fill="{color}" text-anchor="middle">{esc(txt)}</text>'), w


_gid = [0]


def tile(x, y, w, h, glow=None, delay=0.0, inner="", gx=0.0, gy=0.0):
    """Rounded bento tile with an optional soft colour glow from one corner."""
    _gid[0] += 1
    g = f"g{_gid[0]}"
    defs = ""
    fill = TILE
    if glow:
        defs = (f'<defs><radialGradient id="{g}" cx="{gx}" cy="{gy}" r="1.1">'
                f'<stop offset="0" stop-color="{glow}" stop-opacity=".38"/><stop offset=".6" stop-color="{glow}" stop-opacity="0"/></radialGradient></defs>')
    return (f'<g class="up" style="animation-delay:{delay:.2f}s">{defs}'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="24" fill="{fill}" stroke="{LINE}"/>'
            + (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="24" fill="url(#{g})"/>' if glow else "")
            + f'<g transform="translate({x},{y})">{inner}</g></g>')


def pill(txt, x, y, color):
    w = int(len(txt) * 7.8) + 26
    return (f'<rect x="{x - w}" y="{y}" width="{w}" height="28" rx="14" fill="{color}" fill-opacity=".14"/>'
            f'<text x="{x - w / 2}" y="{y + 19}" font-size="13" font-weight="600" fill="{color}" text-anchor="middle">{esc(txt)}</text>')



def neural_tile(w, h):
    """Animated neural network: layered nodes, edges, signal pulses travelling forward."""
    import random
    r = random.Random(7)
    layers = [3, 5, 5, 4, 2]
    top, bot = 70, h - 90
    xs = [40 + i * (w - 80) / (len(layers) - 1) for i in range(len(layers))]
    nodes = []
    for li, n in enumerate(layers):
        ys = [top + (j + 0.5) * (bot - top) / n for j in range(n)]
        nodes.append([(xs[li], y) for y in ys])
    out = ['<defs><radialGradient id="ng"><stop offset="0" stop-color="#93c5fd"/><stop offset="1" stop-color="#93c5fd" stop-opacity="0"/></radialGradient></defs>']
    edges = []
    for li in range(len(layers) - 1):
        for a_ in nodes[li]:
            for b_ in nodes[li + 1]:
                edges.append((a_, b_))
                out.append(f'<line x1="{a_[0]:.0f}" y1="{a_[1]:.0f}" x2="{b_[0]:.0f}" y2="{b_[1]:.0f}" stroke="{ACCENT}" stroke-opacity=".16"/>')
    # signal pulses along random forward paths
    for k in range(16):
        path = []
        j = r.randrange(layers[0])
        for li in range(len(layers)):
            path.append(nodes[li][j])
            if li + 1 < len(layers):
                j = r.randrange(layers[li + 1])
        d = "M" + " L".join(f"{x:.0f},{y:.0f}" for x, y in path)
        col = r.choice([ACCENT, CYAN, VIOLET, ACCENT])
        out.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-opacity=".0"/>')
        if STATIC:
            x, y = path[2]
            out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="3.5" fill="{col}"/>')
        else:
            dur = r.uniform(2.4, 3.6)
            out.append(f'<circle r="3.5" fill="{col}"><animateMotion dur="{dur:.1f}s" begin="{r.uniform(0, 3):.1f}s" repeatCount="indefinite" path="{d}"/>'
                       f'<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;.1;.85;1" dur="{dur:.1f}s" begin="{r.uniform(0, 3):.1f}s" repeatCount="indefinite"/></circle>')
    for li, col in enumerate(nodes):
        for j, (x, y) in enumerate(col):
            out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="16" fill="url(#ng)" opacity=".35" class="pulse" style="animation-delay:{(li * 0.3 + j * 0.17) % 1.6:.2f}s"/>'
                       f'<circle cx="{x:.0f}" cy="{y:.0f}" r="6" fill="{TILE}" stroke="{ACCENT}" stroke-width="2"/>')
    out.append(label("Model", 28, h - 50) + f'<circle class="pulse" cx="31" cy="{h - 26}" r="5" fill="{GREEN}"/>'
               f'<text x="44" y="{h - 20}" font-size="16" font-weight="600" fill="{TEXT}">running</text>')
    return "".join(out)

# ------------------------------------------------------------------ hero bento
def hero():
    W, H = 1200, 480
    role = "I build AI that sees, decides and helps people."
    n = len(role)
    cw = 9.9
    steps = ";".join(str(int(cw * i)) for i in range(n + 1))
    times = ";".join(f"{i / n:.3f}" for i in range(n + 1))
    anim = "" if STATIC else f'<animate attributeName="width" values="{steps}" keyTimes="{times}" dur="2s" begin="0.9s" calcMode="discrete" fill="freeze"/>'
    big = (label("AI / ML Engineer  ·  Astana, Kazakhstan", 40, 56)
           + f'<text x="38" y="190" font-size="84" font-weight="800" fill="{TEXT}" letter-spacing="-2">Maxim</text>'
           + f'<text x="38" y="276" font-size="84" font-weight="800" fill="{TEXT}" letter-spacing="-2">Kirik</text>'
           + f'<clipPath id="ty"><rect x="40" y="318" width="{int(cw * n) if STATIC else 0}" height="34">{anim}</rect></clipPath>'
           + f'<text clip-path="url(#ty)" x="40" y="342" font-size="20" fill="{SUB}">{esc(role)}</text>'
           + "".join(chip(t, x, 400)[0] for t, x in (("Computer Vision", 40), ("AI agents", 204), ("UX / UI", 314))))
    pic = neural_tile(300, H)
    stat = (f'<text x="30" y="100" font-size="64" font-weight="800" fill="{TEXT}">2</text>'
            f'<text x="30" y="136" font-size="17" fill="{SUB}">IEEE papers in 2026</text>'
            f'<text x="30" y="200" font-size="15" fill="{DIM}">+ Scopus publications</text>')
    status = (label("Status", 30, 52)
              + f'<circle class="pulse" cx="38" cy="102" r="7" fill="{GREEN}"/>'
              + f'<text x="56" y="109" font-size="22" font-weight="800" fill="{TEXT}">Open to work</text>'
              + f'<text x="30" y="146" font-size="16" fill="{SUB}">full-time · remote · freelance</text>'
              + f'<text x="30" y="200" font-size="15" fill="{DIM}">Astana · UTC+5</text>')
    body = (tile(0, 0, 580, H, ACCENT, 0.05, big, 0, 0)
            + tile(596, 0, 300, H, ACCENT, 0.2, pic, .5, 0)
            + tile(912, 0, 288, 232, VIOLET, 0.35, stat, 1, 0)
            + tile(912, 248, 288, 232, GREEN, 0.5, status, 1, 1))
    return svg(W, H, body)


# ------------------------------------------------------------------ contact tiles (separate images = clickable)
CONTACTS = [("c-linkedin", "LinkedIn", "linkedin.com/in/maxim-kirik", ACCENT),
            ("c-email", "Email", "m3495245@gmail.com", PINK),
            ("c-github", "GitHub", "All repositories", GREEN)]


def contact(name, sub, color, i):
    W, H = 392, 112
    inner = (f'<text x="28" y="50" font-size="22" font-weight="800" fill="{TEXT}">{esc(name)}</text>'
             f'<text x="28" y="80" font-size="15" fill="{SUB}">{esc(sub)}</text>'
             f'<circle cx="{W - 46}" cy="{H / 2}" r="20" fill="{color}" fill-opacity=".16"/>'
             f'<text x="{W - 46}" y="{H / 2 + 7}" font-size="20" font-weight="800" fill="{color}" text-anchor="middle">↗</text>')
    return svg(W, H, tile(1, 1, W - 2, H - 2, color, 0.1 + i * 0.12, inner, 1, 0))


# ------------------------------------------------------------------ projects
PROJECTS = [
    dict(slug="p-rsl", title="Sign Language AI", tag="In production", color=GREEN,
         text="Russian Sign Language recognition for deaf and hard of hearing users, built for the TilMind platform. "
              "MediaPipe keypoints feed an LSTM / Transformer model running in Docker.",
         stack=["PyTorch", "MediaPipe", "OpenCV", "Docker"]),
    dict(slug="p-xzt", title="XZT-IIoT", tag="Research", color=VIOLET,
         text="Explainable zero-trust access control for industrial IoT: per-request trust scores with feature-level "
              "explanations and a lightweight blockchain audit log.",
         stack=["Python", "scikit-learn", "SHAP"]),
    dict(slug="p-ais", title="Tutas + ConstructionOS", tag="Startup · CDO", color=PINK,
         text="Product structure and UX/UI in the AIS startup: a team task manager and a digital construction "
              "supervision system integrated with the state platform E-Qurylys.",
         stack=["Figma", "Next.js", "UX / UI"]),
    dict(slug="p-coffee", title="Coffee Lake System", tag="Used daily", color=AMBER,
         text="Multilingual digital menu with WhatsApp ordering and Google Sheets as a live CMS, plus a shift-closing "
              "system for baristas with receipt uploads and an admin panel.",
         stack=["Next.js", "Apps Script", "Sheets API"]),
    dict(slug="p-cargo", title="Cargo Request Agent", tag="AI agent", color=CYAN,
         text="Reads logistics WhatsApp groups and turns free text into structured cargo requests: route, weight, "
              "dates, contact. Removes duplicates and feeds a drivers' app.",
         stack=["Node.js", "LLM", "WhatsApp"]),
    dict(slug="p-traffic", title="Fair Traffic Control", tag="IEEE SIST 2026", color=ACCENT,
         text="Deep reinforcement learning agent that controls traffic lights and keeps waiting time fair across "
              "directions, trained in the SUMO simulator. Co-authored paper.",
         stack=["Python", "SUMO", "Deep RL"]),
    dict(slug="p-land", title="Hidden Land Changes", tag="IEEE SIST 2026", color=ACCENT,
         text="Decouples optical and radar satellite signals to find land surface changes hidden from either sensor, "
              "with a tamper-evident blockchain provenance layer.",
         stack=["Python", "Remote sensing", "Blockchain"]),
    dict(slug="p-shorts", title="Shorts Pipeline", tag="Tooling", color=AMBER,
         text="Turns long videos into ready-to-post vertical shorts with automatic subtitles (faster-whisper) and "
              "cut points from scene detection.",
         stack=["Python", "faster-whisper", "FFmpeg"]),
]


def project(p, i):
    W, H = 590, 290
    inner = (f'<text x="32" y="64" font-size="27" font-weight="800" fill="{TEXT}">{esc(p["title"])}</text>'
             + pill(p["tag"], W - 32, 42, p["color"])
             + text_block(p["text"], 32, 110, 60, size=16, lh=25))
    x = 32
    for s_ in p["stack"]:
        c, w = chip(s_, x, 196)
        inner += c
        x += w + 8
    inner += f'<text x="32" y="262" font-size="15" font-weight="600" fill="{p["color"]}">View project ↗</text>'
    return svg(W, H, tile(1, 1, W - 2, H - 2, p["color"], 0.1 + (i % 2) * 0.15, inner, 0, 0))


# ------------------------------------------------------------------ about: experience + stack
EXPERIENCE = [
    ("2026", "ML Engineer", "TilMind · sign language model"),
    ("2026", "CDO", "AIS startup · Tutas, ConstructionOS"),
    ("2025–26", "IT Support Engineer", "Astana IT University"),
    ("2024", "Intern", "Ministry of Digital Development"),
    ("2024–27", "BSc Smart Technology", "Astana IT University"),
]
STACK = ["Python", "PyTorch", "OpenCV", "MediaPipe", "scikit-learn", "C / C++", "STM32", "FreeRTOS",
         "Next.js", "React", "TypeScript", "Node.js", "Docker", "Figma", "Git"]


def about():
    W, H = 1200, 420
    exp = label("Experience & education", 32, 52)
    for i, (yr, role, org) in enumerate(EXPERIENCE):
        y = 100 + i * 64
        exp += (f'<text class="m" x="32" y="{y}" font-size="14" fill="{DIM}">{yr}</text>'
                f'<text x="130" y="{y}" font-size="19" font-weight="800" fill="{TEXT}">{esc(role)}</text>'
                f'<text x="130" y="{y + 24}" font-size="15" fill="{SUB}">{esc(org)}</text>')
    st = label("Stack", 32, 52)
    x, y = 32, 76
    for s_ in STACK:
        w = int(len(s_) * 8.4) + 26
        if x + w > 412 - 28:
            x, y = 32, y + 40
        st += chip(s_, x, y)[0]
        x += w + 8
    return svg(W, H, tile(0, 0, 772, H, ACCENT, 0.1, exp, 0, 1) + tile(788, 0, 412, H, PINK, 0.3, st, 1, 1))


# ------------------------------------------------------------------ achievements bento
ACH = [("IEEE SIST 2026", "Fair predictive traffic signal control", VIOLET),
       ("IEEE SIST 2026", "Optical-radar hidden land change detection", VIOLET),
       ("Scopus", "Research papers in Scopus-indexed venues", VIOLET),
       ("Government", "Internship: Presidential Affairs Administration / Ministry of Digital Development", ACCENT),
       ("WorldSkills", "Competed in the WorldSkills championship", AMBER),
       ("Cisco + Huawei", "Networking and ICT Academy training", CYAN),
       ("E-Qurylys", "State platform integration for ConstructionOS", PINK),
       ("Enactus", "Sign language project submitted to Enactus, Brazil", GREEN),
       ("In production", "Software used daily at a real coffee chain", AMBER)]


def achievements():
    W = 1200
    tw, th, gap = 389, 150, 16
    H = 3 * th + 2 * gap
    body = ""
    for i, (tag, txt, c) in enumerate(ACH):
        x = (i % 3) * (tw + gap)
        y = (i // 3) * (th + gap)
        inner = (f'<circle cx="34" cy="40" r="6" fill="{c}"/>'
                 f'<text x="50" y="46" font-size="15" font-weight="800" fill="{c}">{esc(tag)}</text>'
                 + text_block(txt, 28, 86, 36, size=16.5, color=TEXT, lh=24))
        body += tile(x, y, tw, th, c, 0.08 + i * 0.08, inner, 0, 0)
    return svg(W, H, body)


# ------------------------------------------------------------------ activity
def activity():
    W, H = 1200, 280
    p = ROOT / "data" / "activity.json"
    data = json.loads(p.read_text()) if p.exists() else {"months": [], "total": 0, "streak": 0}
    months = data["months"][-12:]
    inner = label("GitHub activity · last 12 months", 32, 52)
    if months:
        inner += (f'<text x="{W - 34}" y="54" font-size="16" fill="{SUB}" text-anchor="end">'
                  f'<tspan font-weight="800" fill="{TEXT}">{data["total"]}</tspan> contributions</text>')
        mx = max(m["count"] for m in months) or 1
        bw = (W - 64) / len(months)
        for i, m in enumerate(months):
            h = max(6, int(150 * m["count"] / mx))
            x = 32 + i * bw + 10
            inner += (f'<rect class="bar" style="animation-delay:{0.05 * i:.2f}s;transform-origin:bottom;transform-box:fill-box" x="{x:.0f}" y="{230 - h}" width="{bw - 20:.0f}" height="{h}" rx="8" fill="{ACCENT}" fill-opacity="{0.35 + 0.65 * m["count"] / mx:.2f}"/>'
                      f'<text x="{x + (bw - 20) / 2:.0f}" y="258" font-size="13" fill="{DIM}" text-anchor="middle">{m["label"]}</text>')
    else:
        inner += f'<text x="{W / 2}" y="160" font-size="16" fill="{DIM}" text-anchor="middle">Updating…</text>'
    return svg(W, H, tile(1, 1, W - 2, H - 2, ACCENT, 0.1, inner, 1, 0))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("*.svg"):
        old.unlink()
    (OUT / "hero.svg").write_text(hero())
    for i, (slug, name, sub, c) in enumerate(CONTACTS):
        (OUT / f"{slug}.svg").write_text(contact(name, sub, c, i))
    for i, p in enumerate(PROJECTS):
        (OUT / f"{p['slug']}.svg").write_text(project(p, i))
    (OUT / "about.svg").write_text(about())
    (OUT / "achievements.svg").write_text(achievements())
    (OUT / "activity.svg").write_text(activity())
    print("cards written to", OUT)


if __name__ == "__main__":
    main()
