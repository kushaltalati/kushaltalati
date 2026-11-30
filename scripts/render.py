#!/usr/bin/env python3
"""Render the Codeforces-style profile page as stacked white SVG slices.

Every slice is 1000px wide so they line up into one continuous page.
Re-run it to refresh; rating data comes from the public Codeforces API. If the API is down, the existing files are kept.
"""
import datetime
import json
import os
import sys
import urllib.request

HANDLE = "kushaltalati_07"
W = 1000
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")

SERIF = "'Times New Roman',Times,'Liberation Serif',serif"
SANS = "Verdana,'DejaVu Sans',Arial,sans-serif"
MONO = "Consolas,'Courier New','DejaVu Sans Mono',monospace"
BORDER = "#b9b9b9"
BLUE = "#3b5998"
GRID = "#e1e1e1"

RANKS = [  # lower bound, name, colour (Codeforces rank colours)
    (0, "newbie", "#808080"), (1200, "pupil", "#008000"), (1400, "specialist", "#03a89e"),
    (1600, "expert", "#0000ff"), (1900, "candidate master", "#aa00aa"), (2100, "master", "#ff8c00"),
]


def rank_of(r):
    out = RANKS[0]
    for lo, name, col in RANKS:
        if r >= lo:
            out = (lo, name, col)
    return out


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def svg(h, body, top=False, bottom=False, width=W, left=True, right=True, style=""):
    """A white slice with page borders on the sides; rounded top / bottom when asked."""
    r = 8
    x0, x1 = 0.5, width - 0.5
    path = []
    path.append(f"M{x0},{h}" if not bottom else f"M{x0},{h - r}")
    path.append(f"V{r}" if top else "V0")
    if top:
        path.append(f"Q{x0},{x0} {r},{x0} H{width - r} Q{x1},{x0} {x1},{r}")
    else:
        path.append(f"M{x1},0")
    path.append(f"V{h - r}" if bottom else f"V{h}")
    if bottom:
        path.append(f"Q{x1},{h - .5} {width - r},{h - .5} H{r} Q{x0},{h - .5} {x0},{h - r}")
    bg_top = f"M0,{r} Q0,0 {r},0 H{width - r} Q{width},0 {width},{r}" if top else f"M0,0 H{width}"
    bg_bot = f"V{h - r} Q{width},{h} {width - r},{h} H{r} Q0,{h} 0,{h - r} Z" if bottom else f"V{h} H0 Z"
    edges = ""
    if left:
        edges += f'<path d="M{x0},{0 if not top else r} V{h if not bottom else h - r}" stroke="{BORDER}" fill="none"/>'
    if right:
        edges += f'<path d="M{x1},{0 if not top else r} V{h if not bottom else h - r}" stroke="{BORDER}" fill="none"/>'
    caps = ""
    if top:
        caps += (f'<path d="M{x0},{r + 1} V{r} Q{x0},{x0} {r},{x0} H{width - r} Q{x1},{x0} {x1},{r} V{r + 1}" '
                 f'stroke="{BORDER}" fill="none"/>')
    if bottom:
        caps += (f'<path d="M{x1},{h - r - 1} V{h - r} Q{x1},{h - .5} {width - r},{h - .5} H{r} '
                 f'Q{x0},{h - .5} {x0},{h - r} V{h - r - 1}" stroke="{BORDER}" fill="none"/>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{h}" viewBox="0 0 {width} {h}">'
            f'<style>.s{{font-family:{SERIF}}}.v{{font-family:{SANS}}}.m{{font-family:{MONO}}}{style}</style>'
            f'<path d="{bg_top} {bg_bot}" fill="#ffffff"/>{edges}{caps}{body}</svg>')


def write(name, text):
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(text)


def side_box(x, y, w, title, lines_svg, h):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="#fff" stroke="{GRID}"/>'
            f'<path d="M{x},{y + 30} H{x + w}" stroke="{GRID}"/>'
            f'<text x="{x + 12}" y="{y + 20}" class="v" font-size="13" fill="{BLUE}">→ {esc(title)}</text>'
            f'{lines_svg}')


# ---------------------------------------------------------------- statement
def statement(rating, max_rating, contests):
    _, cur_name, cur_col = rank_of(rating)
    _, max_name, max_col = rank_of(max_rating)
    b = []
    # top bar + menu
    b.append(f'<rect x="1" y="1" width="{W - 2}" height="52" rx="7" fill="#f7f7f7"/><rect x="1" y="30" width="{W - 2}" height="23" fill="#f7f7f7"/>')
    b.append(f'<path d="M1,53 H{W - 1}" stroke="{GRID}"/>')
    b.append(f'<text x="24" y="35" class="v" font-size="20" font-weight="bold" fill="#333">kushal<tspan fill="{BLUE}">talati</tspan></text>')
    menu = ["HOME", "PROBLEMSET", "SUBMISSIONS", "RATING", "CONTACT"]
    x = 210
    for i, m in enumerate(menu):
        col = "#000" if i != 1 else BLUE
        b.append(f'<text x="{x}" y="33" class="v" font-size="12" fill="{col}" font-weight="{"bold" if i == 1 else "normal"}">{m}</text>')
        x += len(m) * 8.6 + 26
    b.append(f'<text x="{W - 24}" y="33" class="v" font-size="12" fill="#888" text-anchor="end">Surat, India</text>')

    # problem statement, main column 32..680
    cx = 356
    b.append(f'<text x="{cx}" y="104" class="s" font-size="30" font-weight="bold" text-anchor="middle">K. Kushal Talati</text>')
    for i, t in enumerate(["time limit per test: 84 nanoseconds", "memory limit per test: 12 megabytes",
                           "input: a hard problem", "output: a fast, tested solution"]):
        b.append(f'<text x="{cx}" y="{130 + i * 20}" class="s" font-size="16" text-anchor="middle">{t}</text>')
    para = [
        'You are given a computer science student at <tspan font-style="italic">Scaler School of Technology</tspan>',
        'and <tspan font-style="italic">BITS Pilani</tspan> who solves problems in three dimensions: <tspan font-weight="bold">systems</tspan>',
        '(C++ where every nanosecond is measured), <tspan font-weight="bold">agents</tspan> (Python that lets AI act',
        'on real software) and <tspan font-weight="bold">products</tspan> (full-stack apps people use).',
    ]
    for i, t in enumerate(para):
        b.append(f'<text x="32" y="{236 + i * 24}" class="s" font-size="18">{t}</text>')
    b.append('<text x="32" y="344" class="s" font-size="18">Determine whether this candidate should join your team in <tspan font-weight="bold">2027</tspan>.</text>')
    b.append('<text x="32" y="388" class="s" font-size="22" font-weight="bold">Constraints</text>')
    cons = [
        '<tspan font-style="italic">merged PRs into microsoft/PyRIT</tspan> = 6',
        '<tspan font-style="italic">problems solved</tspan> ≥ 2000, <tspan font-style="italic">CodeChef max</tspan> = 1690',
        f'<tspan font-style="italic">Codeforces max</tspan> = {max_rating} over {contests} rated contests',
        'qualified for the <tspan font-style="italic">ICPC 2026 Chennai Regionals</tspan>, team O(1) hope',
        'It is guaranteed that the answer exists.',
    ]
    for i, t in enumerate(cons):
        b.append(f'<text x="50" y="{416 + i * 26}" class="s" font-size="18">•  {t}</text>')

    # sidebar 710..976
    sx, sw = 710, 266
    lines = (f'<circle class="pulse" cx="{sx + 18}" cy="122" r="5" fill="#0a0"/>'
             f'<text x="{sx + 30}" y="127" class="v" font-size="12" fill="#0a0" font-weight="bold">Contest is running</text>'
             f'<text x="{sx + 12}" y="150" class="v" font-size="12" fill="#333">open to: systems, infra, AI agents</text>'
             f'<text x="{sx + 12}" y="170" class="v" font-size="12" fill="#333">format: internship, summer 2027</text>')
    b.append(side_box(sx, 76, sw, "Summer Internships 2027", lines, 110))
    y0 = 206
    rows = [
        ("Rating", f'<tspan fill="{cur_col}" font-weight="bold">{rating}</tspan> <tspan fill="#888">({cur_name})</tspan>'),
        ("Max", f'<tspan fill="{max_col}" font-weight="bold">{max_rating}</tspan> <tspan fill="#888">({max_name})</tspan>'),
        ("Contribution", '<tspan fill="#0a0" font-weight="bold">+6</tspan> <tspan fill="#888">merged PRs</tspan>'),
        ("ICPC", "Chennai regionals 2026"),
        ("Solved", "2000+ problems"),
    ]
    rl = f'<text x="{sx + 12}" y="{y0 + 54}" class="v" font-size="15" font-weight="bold" fill="{cur_col}">{HANDLE}</text>'
    for i, (k, v) in enumerate(rows):
        rl += f'<text x="{sx + 12}" y="{y0 + 82 + i * 22}" class="v" font-size="12" fill="#333">{k}: {v}</text>'
    b.append(side_box(sx, y0, sw, "Contestant", rl, 186))
    style = ".pulse{animation:p 1.6s ease-in-out infinite;transform-origin:728px 122px}@keyframes p{0%,100%{opacity:1;transform:scale(1)}50%{opacity:.35;transform:scale(1.5)}}"
    write("statement.svg", svg(540, "".join(b), top=True, style=style))


# ---------------------------------------------------------------- submissions
COLS = [("When", 24), ("Problem", 124), ("Lang", 590), ("Verdict", 694), ("Note", 862)]
SUBS = [
    ("Oct 2026", "microsoft/PyRIT", "6 merged PRs to Microsoft's AI red-teaming toolkit", "Python 3", "6 merged"),
    ("Oct 2026", "Low-latency order book", "std::map vs heap vs tick array + bitmap · team of 2", "C++17", "p99 84 ns"),
    ("Nov 2026", "resumancer", "job posting in, tailored one-page resume out", "Python 3", "Claude skill"),
    ("Jul 2026", "Scaler AI Labs · SDE intern", "RL environments: production-app replicas + graders", "Python, TS", "9 months"),
    ("Jun 2026", "aegis", "content moderation: 7 harm classes, human review", "TypeScript", "live demo"),
    ("Jun 2026", "web-automation-agent", "an LLM drives a real browser: perceive, decide, act", "Python 3", "Playwright"),
    ("Jun 2026", "search-typeahead", "autocomplete over a consistent-hashing cache", "Node.js", "sys design"),
    ("Jun 2026", "minidb", "relational DB engine from scratch: B-tree, MVCC", "C++17", "team"),
    ("May 2026", "notebooklm-rag", "upload a PDF, chat with it: chunk, embed, retrieve", "TypeScript", "live demo"),
    ("Oct 2025", "poker", "multiplayer Texas Hold'em over WebSockets", "JavaScript", "live demo"),
]


def submissions_head():
    b = [f'<text x="24" y="40" class="v" font-size="17" font-weight="bold" fill="#000">Submissions</text>',
         f'<text x="{W - 24}" y="40" class="v" font-size="11" fill="#888" text-anchor="end">click a row to open it</text>',
         f'<rect x="16" y="56" width="{W - 32}" height="34" fill="#f1f1f1" stroke="{GRID}"/>']
    for name, x in COLS:
        b.append(f'<text x="{x}" y="78" class="v" font-size="12" font-weight="bold" fill="#333">{name}</text>')
    write("sub-head.svg", svg(90, "".join(b)))


def submission_row(i, row):
    when, title, sub, lang, note = row
    h = 58
    fill = "#ffffff" if i % 2 else "#f8f8f8"
    d0 = 0.4 + i * 0.45  # stagger start per row
    tests = 11 + (i * 7) % 23
    b = [f'<rect x="16" y="0" width="{W - 32}" height="{h}" fill="{fill}" stroke="{GRID}"/>',
         f'<text x="24" y="34" class="v" font-size="12" fill="#333">{when}</text>',
         f'<text x="124" y="25" class="v" font-size="14" font-weight="bold" fill="{BLUE}">{esc(title)}</text>',
         f'<text x="124" y="45" class="v" font-size="11.5" fill="#666">{esc(sub)}</text>',
         f'<text x="590" y="34" class="v" font-size="12" fill="#333">{esc(lang)}</text>']
    steps = ["In queue", "Running on test 1", f"Running on test {tests // 2}", f"Running on test {tests}"]
    for k, s in enumerate(steps):
        b.append(f'<text x="694" y="34" class="v f" font-size="12" fill="#666" style="animation-delay:{d0 + k * 0.22:.2f}s">{s}</text>')
    b.append(f'<text x="694" y="34" class="v ac" font-size="13" font-weight="bold" fill="#0a0" style="animation-delay:{d0 + 4 * 0.22:.2f}s">Accepted</text>')
    b.append(f'<text x="862" y="34" class="v ac" font-size="12" fill="#333" style="animation-delay:{d0 + 4 * 0.22:.2f}s">{esc(note)}</text>')
    b.append(f'<text x="{W - 26}" y="34" class="v" font-size="14" fill="#bbb" text-anchor="end">›</text>')
    style = (".f{opacity:0;animation:f .22s linear}@keyframes f{0%,100%{opacity:1}}"
             ".ac{opacity:0;animation:a .3s ease-out forwards}@keyframes a{to{opacity:1}}")
    write(f"sub-{i + 1}.svg", svg(h, "".join(b), style=style))


# ---------------------------------------------------------------- rating graph
def rating_graph(hist):
    H, L, R, T, B = 360, 64, 32, 58, 48
    lo, hi = 300, max(1700, max(x["newRating"] for x in hist) + 150)
    ts = [x["ratingUpdateTimeSeconds"] for x in hist]
    t0, t1 = min(ts), max(ts)

    def X(t): return L + (t - t0) / max(1, (t1 - t0)) * (W - L - R)
    def Y(r): return T + (hi - r) / (hi - lo) * (H - T - B)

    bands = [(0, 1200, "#e5e5e5"), (1200, 1400, "#c8f7c8"), (1400, 1600, "#c6efe2"), (1600, 1900, "#dadaff"),
             (1900, 2100, "#f5c8f5"), (2100, 2400, "#ffe6b3")]
    b = [f'<text x="24" y="34" class="v" font-size="17" font-weight="bold">Rating</text>',
         f'<text x="{W - 24}" y="34" class="v" font-size="11" fill="#888" text-anchor="end">'
         f'{HANDLE} · {len(hist)} rated contests · data from the Codeforces API</text>']
    for a, c, col in bands:
        y1, y2 = Y(min(c, hi)), Y(max(a, lo))
        if y2 > y1:
            b.append(f'<rect x="{L}" y="{y1:.1f}" width="{W - L - R}" height="{y2 - y1:.1f}" fill="{col}"/>')
    for r in range(400, hi + 1, 200):
        b.append(f'<text x="{L - 8}" y="{Y(r) + 4:.1f}" class="v" font-size="11" fill="#666" text-anchor="end">{r}</text>')
    y_first = datetime.datetime.fromtimestamp(t0, datetime.timezone.utc).year + 1
    y_last = datetime.datetime.fromtimestamp(t1, datetime.timezone.utc).year
    for yr in range(y_first, y_last + 1):
        t = datetime.datetime(yr, 1, 1, tzinfo=datetime.timezone.utc).timestamp()
        b.append(f'<line x1="{X(t):.1f}" x2="{X(t):.1f}" y1="{T}" y2="{H - B}" stroke="#bbb" stroke-dasharray="3 3"/>'
                 f'<text x="{X(t):.1f}" y="{H - B + 18}" class="v" font-size="11" fill="#666" text-anchor="middle">Jan {yr}</text>')
    nxt = next((lo_ for lo_, _, _ in RANKS if lo_ > max(x["newRating"] for x in hist)), None)
    if nxt:
        name = rank_of(nxt)[1]
        b.append(f'<line x1="{L}" x2="{W - R}" y1="{Y(nxt):.1f}" y2="{Y(nxt):.1f}" stroke="#6666ff" stroke-dasharray="6 4"/>'
                 f'<text x="{W - R - 6}" y="{Y(nxt) - 6:.1f}" class="v" font-size="11" fill="#4444cc" text-anchor="end">next: {name} ({nxt})</text>')
    pts = " ".join(f"{X(x['ratingUpdateTimeSeconds']):.1f},{Y(x['newRating']):.1f}" for x in hist)
    b.append(f'<polyline class="line" pathLength="1" points="{pts}" fill="none" stroke="#edc240" stroke-width="2.2"/>')
    n = len(hist)
    for i, x in enumerate(hist):
        b.append(f'<circle class="pt" style="animation-delay:{0.3 + 2.2 * i / n:.2f}s" cx="{X(x["ratingUpdateTimeSeconds"]):.1f}" '
                 f'cy="{Y(x["newRating"]):.1f}" r="3.2" fill="#fff" stroke="#edc240" stroke-width="2"/>')
    m = max(hist, key=lambda x: x["newRating"])
    mx, my = X(m["ratingUpdateTimeSeconds"]), Y(m["newRating"])
    _, mname, mcol = rank_of(m["newRating"])
    b.append(f'<g class="mx"><circle cx="{mx:.1f}" cy="{my:.1f}" r="5.5" fill="{mcol}"/>'
             f'<text x="{mx:.1f}" y="{my - 13:.1f}" class="v" font-size="12" font-weight="bold" fill="{mcol}" text-anchor="middle">'
             f'max {m["newRating"]} · {mname}</text></g>')
    last = hist[-1]
    lx, ly = X(last["ratingUpdateTimeSeconds"]), Y(last["newRating"])
    b.append(f'<circle class="now" cx="{lx:.1f}" cy="{ly:.1f}" r="5" fill="none" stroke="#edc240" stroke-width="2"/>')
    style = (".line{stroke-dasharray:1;stroke-dashoffset:1;animation:d 2.6s ease-out .3s forwards}@keyframes d{to{stroke-dashoffset:0}}"
             ".pt{opacity:0;animation:o .3s forwards}@keyframes o{to{opacity:1}}"
             ".mx{opacity:0;animation:o .5s 2.9s forwards}"
             f".now{{transform-origin:{lx:.1f}px {ly:.1f}px;animation:r 2s 3s ease-out infinite;opacity:0}}"
             "@keyframes r{0%{opacity:.9;transform:scale(1)}100%{opacity:0;transform:scale(3)}}")
    write("rating.svg", svg(H, "".join(b), style=style))


# ---------------------------------------------------------------- tags, example, note, buttons
TAGS = ["icpc-2026-chennai-regionals", "codeforces *1418", "codechef 3★ *1690", "shaastra-iitm-finalist",
        "hpair-2025-tokyo", "open-source", "low-latency", "ai-agents", "rl-environments", "c++", "python",
        "typescript", "java", "go", "next.js", "nestjs", "fastapi", "postgres", "redis", "docker",
        "kubernetes", "terraform"]


def tags():
    b = ['<text x="24" y="34" class="v" font-size="17" font-weight="bold">Problem tags</text>']
    x, y = 24, 52
    for t in TAGS:
        w = len(t) * 7.1 + 18
        if x + w > W - 24:
            x, y = 24, y + 32
        b.append(f'<rect x="{x}" y="{y}" width="{w:.0f}" height="24" rx="3" fill="#f5f5f5" stroke="#ccc"/>'
                 f'<text x="{x + 9}" y="{y + 16}" class="v" font-size="12" fill="#555">{esc(t)}</text>')
        x += w + 8
    write("tags.svg", svg(y + 44, "".join(b)))


def example():
    cmd = "contact kushaltalati"
    out = ["kushal.bt21@gmail.com", "linkedin.com/in/kushaltalati",
           "codeforces.com/profile/kushaltalati_07"]
    n = len(cmd)
    cw = 8.8  # monospace char width at 16px
    b = ['<text x="24" y="34" class="v" font-size="17" font-weight="bold">Example</text>',
         f'<rect x="24" y="52" width="{W - 48}" height="76" fill="#f8f8f8" stroke="#ccc"/>',
         f'<rect x="24" y="52" width="{W - 48}" height="26" fill="#efefef" stroke="#ccc"/>',
         '<text x="34" y="70" class="v" font-size="13" font-weight="bold">input</text>',
         f'<text x="{W - 34}" y="70" class="v" font-size="12" fill="{BLUE}" text-anchor="end">Copy</text>',
         f'<clipPath id="ty"><rect class="typ" x="36" y="84" width="{n * cw:.0f}" height="34"/></clipPath>',
         f'<text x="36" y="108" class="m" font-size="16" textLength="{n * cw:.0f}" lengthAdjust="spacingAndGlyphs" clip-path="url(#ty)">{cmd}</text>',
         f'<rect class="caret" x="36" y="94" width="9" height="18" fill="#333"/>',
         f'<rect x="24" y="146" width="{W - 48}" height="120" fill="#f8f8f8" stroke="#ccc"/>',
         f'<rect x="24" y="146" width="{W - 48}" height="26" fill="#efefef" stroke="#ccc"/>',
         '<text x="34" y="164" class="v" font-size="13" font-weight="bold">output</text>',
         f'<text x="{W - 34}" y="164" class="v" font-size="12" fill="{BLUE}" text-anchor="end">Copy</text>']
    for i, line in enumerate(out):
        b.append(f'<text x="36" y="{200 + i * 24}" class="m o" font-size="16" style="animation-delay:{1.9 + i * 0.25:.2f}s">{line}</text>')
    T = 1.6
    style = (f".typ{{transform-origin:36px 0;transform:scaleX(0);animation:t {T}s steps({n}) .3s forwards}}"
             "@keyframes t{to{transform:scaleX(1)}}"
             f".caret{{animation:c {T}s steps({n}) .3s forwards,b 1s steps(1) {T + .3}s infinite}}"
             f"@keyframes c{{to{{transform:translateX({n * cw:.0f}px)}}}}"
             "@keyframes b{50%{opacity:0}}"
             ".o{opacity:0;animation:o .3s forwards}@keyframes o{to{opacity:1}}")
    write("example.svg", svg(290, "".join(b), style=style))


def note():
    b = ['<text x="24" y="34" class="v" font-size="17" font-weight="bold">Note</text>',
         '<text x="24" y="66" class="s" font-size="18">I like problems where the right answer is measurable: a latency percentile,</text>',
         '<text x="24" y="90" class="s" font-size="18">a merged pull request, a green verdict. Looking for <tspan font-weight="bold">2027 internships</tspan> in systems,</text>',
         '<text x="24" y="114" class="s" font-size="18">infrastructure and AI agents. Pick a button below to submit.</text>']
    write("note.svg", svg(134, "".join(b)))


BUTTONS = [("Submit by email", "#0a0"), ("LinkedIn", BLUE), ("Codeforces", BLUE), ("CodeChef", BLUE)]


def buttons():
    bw = W // len(BUTTONS)
    for i, (label, col) in enumerate(BUTTONS):
        primary = i == 0
        fill = "#e6f4e6" if primary else "#f3f3f3"
        b = (f'<rect x="{14 if i == 0 else 8}" y="8" width="{bw - 22}" height="42" rx="5" fill="{fill}" stroke="#bbb"/>'
             f'<text x="{bw / 2 + (3 if i == 0 else 0)}" y="35" class="v" font-size="14" font-weight="bold" fill="{col}" text-anchor="middle">{label} →</text>')
        write(f"btn-{i + 1}.svg", svg(58, b, width=bw, left=(i == 0), right=(i == len(BUTTONS) - 1)))


def footer():
    b = (f'<text x="{W / 2}" y="30" class="v" font-size="11" fill="#999" text-anchor="middle">'
         'rendered by scripts/render.py · rating data from the Codeforces API</text>')
    write("footer.svg", svg(52, b, bottom=True))


def fetch(url):
    with urllib.request.urlopen(url, timeout=30) as r:
        data = json.load(r)
    if data.get("status") != "OK":
        raise RuntimeError(data)
    return data["result"]


def main():
    os.makedirs(OUT, exist_ok=True)
    try:
        hist = fetch(f"https://codeforces.com/api/user.rating?handle={HANDLE}")
        info = fetch(f"https://codeforces.com/api/user.info?handles={HANDLE}")[0]
    except Exception as e:  # keep the last good render
        print(f"Codeforces API unavailable, keeping existing assets: {e}", file=sys.stderr)
        return
    statement(info.get("rating", hist[-1]["newRating"]), info.get("maxRating", max(x["newRating"] for x in hist)), len(hist))
    submissions_head()
    for i, row in enumerate(SUBS):
        submission_row(i, row)
    rating_graph(hist)
    tags()
    example()
    note()
    buttons()
    footer()


if __name__ == "__main__":
    main()
