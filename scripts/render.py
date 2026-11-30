#!/usr/bin/env python3
"""Render the Codeforces-style profile page as stacked white SVG slices.

Every slice is 1000px wide so they line up into one continuous page.
Re-run it to refresh; rating data comes from the public Codeforces API. If the API is down, the existing files are kept.
"""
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


# ---------------------------------------------------------------- nav bar (one slice per link)
NAV = [("logo", 190), ("HOME", 80), ("PROBLEMSET", 130), ("SUBMISSIONS", 130), ("RATING", 90), ("CONTACT", 100), ("where", 280)]


def nav():
    h, r = 53, 8
    for i, (label, w) in enumerate(NAV):
        first, last = i == 0, i == len(NAV) - 1
        if first:
            bg = f"M0,{h} V{r} Q0,0 {r},0 H{w} V{h} Z"
            edge = f'<path d="M.5,{h} V{r} Q.5,.5 {r},.5 H{w}" stroke="{BORDER}" fill="none"/>'
        elif last:
            bg = f"M0,0 H{w - r} Q{w},0 {w},{r} V{h} H0 Z"
            edge = f'<path d="M0,.5 H{w - r} Q{w - .5},.5 {w - .5},{r} V{h}" stroke="{BORDER}" fill="none"/>'
        else:
            bg = f"M0,0 H{w} V{h} H0 Z"
            edge = f'<path d="M0,.5 H{w}" stroke="{BORDER}" fill="none"/>'
        if label == "logo":
            t = f'<text x="24" y="35" class="v" font-size="20" font-weight="bold" fill="#333">kushal<tspan fill="{BLUE}">talati</tspan></text>'
        elif label == "where":
            t = f'<text x="{w - 24}" y="33" class="v" font-size="12" fill="#888" text-anchor="end">Surat, India</text>'
        else:
            on = label == "PROBLEMSET"
            t = (f'<text x="{w / 2}" y="33" class="v" font-size="12" text-anchor="middle" fill="{BLUE if on else "#000"}" '
                 f'font-weight="{"bold" if on else "normal"}">{label}</text>')
            if on:
                t += f'<rect x="{w / 2 - 44}" y="41" width="88" height="2" fill="{BLUE}"/>'
        body = (f'<path d="{bg}" fill="#f7f7f7"/>{edge}<path d="M0,{h - .5} H{w}" stroke="{GRID}" fill="none"/>{t}')
        write(f"nav-{i + 1}.svg",
              f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
              f'<style>.v{{font-family:{SANS}}}</style>{body}</svg>')


# ---------------------------------------------------------------- statement
def statement(max_rating, contests):
    _, max_name, max_col = rank_of(max_rating)
    b = []
    cx = 356
    b.append(f'<text x="{cx}" y="58" class="s" font-size="30" font-weight="bold" text-anchor="middle">K. Kushal Talati</text>')
    for i, t in enumerate(["time limit per test: 84 nanoseconds", "memory limit per test: 12 megabytes",
                           "input: a hard problem", "output: a fast, tested solution"]):
        b.append(f'<text x="{cx}" y="{84 + i * 20}" class="s" font-size="16" text-anchor="middle">{t}</text>')
    para = [
        'You are given a computer science student at <tspan font-style="italic">Scaler School of Technology</tspan>',
        'and <tspan font-style="italic">BITS Pilani</tspan> who solves problems in three dimensions: <tspan font-weight="bold">systems</tspan>',
        '(C++ where every nanosecond is measured), <tspan font-weight="bold">agents</tspan> (Python that lets AI act',
        'on real software) and <tspan font-weight="bold">products</tspan> (full-stack apps people use).',
    ]
    for i, t in enumerate(para):
        b.append(f'<text x="32" y="{190 + i * 24}" class="s" font-size="18">{t}</text>')
    b.append('<text x="32" y="298" class="s" font-size="18">Determine whether this candidate should join your team in <tspan font-weight="bold">2027</tspan>.</text>')
    b.append('<text x="32" y="342" class="s" font-size="22" font-weight="bold">Constraints</text>')
    cons = [
        '<tspan font-style="italic">merged PRs into microsoft/PyRIT</tspan> = 6',
        '<tspan font-style="italic">problems solved</tspan> ≥ 2000, <tspan font-style="italic">CodeChef max</tspan> = 1690',
        f'<tspan font-style="italic">Codeforces max</tspan> = {max_rating} over {contests} rated contests',
        'qualified for the <tspan font-style="italic">ICPC 2026 Chennai Regionals</tspan>, team O(1) hope',
        'It is guaranteed that the answer exists.',
    ]
    for i, t in enumerate(cons):
        b.append(f'<text x="50" y="{370 + i * 26}" class="s" font-size="18">•  {t}</text>')

    sx, sw = 710, 266
    lines = (f'<circle class="pulse" cx="{sx + 18}" cy="76" r="5" fill="#0a0"/>'
             f'<text x="{sx + 30}" y="81" class="v" font-size="12" fill="#0a0" font-weight="bold">Contest is running</text>'
             f'<text x="{sx + 12}" y="104" class="v" font-size="12" fill="#333">open to: systems, infra, AI agents</text>'
             f'<text x="{sx + 12}" y="124" class="v" font-size="12" fill="#333">format: internship, summer 2027</text>')
    b.append(side_box(sx, 30, sw, "Summer Internships 2027", lines, 110))
    y0 = 160
    rows = [
        ("Max rating", f'<tspan fill="{max_col}" font-weight="bold">{max_rating}</tspan> <tspan fill="#888">({max_name})</tspan>'),
        ("Contribution", '<tspan fill="#0a0" font-weight="bold">+6</tspan> <tspan fill="#888">merged PRs</tspan>'),
        ("ICPC", "Chennai regionals 2026"),
        ("Solved", "2000+ problems"),
    ]
    rl = f'<text x="{sx + 12}" y="{y0 + 54}" class="v" font-size="15" font-weight="bold" fill="{max_col}">{HANDLE}</text>'
    for i, (k, v) in enumerate(rows):
        rl += f'<text x="{sx + 12}" y="{y0 + 82 + i * 22}" class="v" font-size="12" fill="#333">{k}: {v}</text>'
    b.append(side_box(sx, y0, sw, "Contestant", rl, 164))
    style = f".pulse{{animation:p 1.6s ease-in-out infinite;transform-origin:{sx + 18}px 76px}}@keyframes p{{0%,100%{{opacity:1;transform:scale(1)}}50%{{opacity:.35;transform:scale(1.5)}}}}"
    write("statement.svg", svg(496, "".join(b), style=style))


# ---------------------------------------------------------------- submissions
NOTE_X = 884
COLS = [("When", 24), ("Problem", 124), ("Lang", 590), ("Verdict", 694), ("Note", NOTE_X)]
# title -> rejected verdict (an earlier attempt of the row above it)
REJECTED = {"Low-latency order book · first attempt": "Time limit exceeded on test 5"}
SUBS = [
    ("Oct 2026", "microsoft/PyRIT", "6 merged PRs to Microsoft's AI red-teaming toolkit", "Python 3", "6 merged"),
    ("Oct 2026", "Low-latency order book", "flat tick array + occupancy bitmap · team of 2", "C++17", "p99 84 ns"),
    ("Oct 2026", "Low-latency order book · first attempt", "std::map baseline: tree walk and malloc on every order", "C++17", "5x slower"),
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

    def flash(text, start, dur, fill_="#666", size=12, x=694):
        b.append(f'<text x="{x}" y="34" class="v f" font-size="{size}" fill="{fill_}" '
                 f'style="animation-duration:{dur:.2f}s;animation-delay:{start:.2f}s">{esc(text)}</text>')

    t = d0
    for s in ["In queue", "Running on test 1", f"Running on test {tests // 2}", f"Running on test {tests}"]:
        flash(s, t, .22); t += .22
    if title in REJECTED:  # an earlier attempt, listed the way a status page lists every submission
        b.append(f'<text x="694" y="34" class="v ac" font-size="11" fill="#0000aa" style="animation-delay:{t:.2f}s">{esc(REJECTED[title])}</text>')
    else:
        b.append(f'<text x="694" y="34" class="v ac" font-size="13" font-weight="bold" fill="#0a0" style="animation-delay:{t:.2f}s">Accepted</text>')
    b.append(f'<text x="{NOTE_X}" y="34" class="v ac" font-size="12" fill="#333" style="animation-delay:{t:.2f}s">{esc(note)}</text>')
    b.append(f'<text x="{W - 26}" y="34" class="v" font-size="14" fill="#bbb" text-anchor="end">›</text>')
    style = (".f{opacity:0;animation:f .22s linear}@keyframes f{0%,100%{opacity:1}}"
             ".ac{opacity:0;animation:a .3s ease-out forwards}@keyframes a{to{opacity:1}}")
    write(f"sub-{i + 1}.svg", svg(h, "".join(b), style=style))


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


OUTPUT = ["kushal.bt21@gmail.com", "linkedin.com/in/kushaltalati", "codeforces.com/profile/kushaltalati_07"]


def example():
    """Input box + output header in one slice, then one slice per output line so each line can be a link."""
    cmd = "contact kushaltalati"
    n = len(cmd)
    cw = 8.8  # monospace char width at 16px
    b = ['<text x="24" y="34" class="v" font-size="17" font-weight="bold">Example</text>',
         f'<rect x="24" y="52" width="{W - 48}" height="76" fill="#f8f8f8" stroke="#ccc"/>',
         f'<rect x="24" y="52" width="{W - 48}" height="26" fill="#efefef" stroke="#ccc"/>',
         '<text x="34" y="70" class="v" font-size="13" font-weight="bold">input</text>',
         f'<clipPath id="ty"><rect class="typ" x="36" y="84" width="{n * cw:.0f}" height="34"/></clipPath>',
         f'<text x="36" y="108" class="m" font-size="16" textLength="{n * cw:.0f}" lengthAdjust="spacingAndGlyphs" clip-path="url(#ty)">{cmd}</text>',
         f'<rect class="caret" x="36" y="94" width="9" height="18" fill="#333"/>',
         f'<rect x="24" y="172" width="{W - 48}" height="12" fill="#f8f8f8"/>',
         f'<rect x="24" y="146" width="{W - 48}" height="26" fill="#efefef" stroke="#ccc"/>',
         f'<path d="M24,172 V184 M{W - 24},172 V184" stroke="#ccc"/>',
         '<text x="34" y="164" class="v" font-size="13" font-weight="bold">output</text>',
         f'<text x="{W - 34}" y="164" class="v" font-size="11" fill="#888" text-anchor="end">click a line to open it</text>']
    T = 1.6
    style = (f".typ{{transform-origin:36px 0;transform:scaleX(0);animation:t {T}s steps({n}) .3s forwards}}"
             "@keyframes t{to{transform:scaleX(1)}}"
             f".caret{{animation:c {T}s steps({n}) .3s forwards,b 1s steps(1) {T + .3}s infinite}}"
             f"@keyframes c{{to{{transform:translateX({n * cw:.0f}px)}}}}"
             "@keyframes b{50%{opacity:0}}")
    write("example.svg", svg(184, "".join(b), style=style))
    ostyle = ".o{opacity:0;animation:o .3s forwards}@keyframes o{to{opacity:1}}"
    for i, line in enumerate(OUTPUT):
        body = (f'<rect x="24" y="0" width="{W - 48}" height="26" fill="#f8f8f8"/>'
                f'<path d="M24,0 V26 M{W - 24},0 V26" stroke="#ccc"/>'
                f'<g class="o" style="animation-delay:{1.9 + i * 0.25:.2f}s">'
                f'<text x="36" y="18" class="m" font-size="16" fill="{BLUE}">{line}</text>'
                f'<text x="{W - 36}" y="18" class="v" font-size="12" fill="{BLUE}" text-anchor="end">open ↗</text></g>')
        write(f"out-{i + 1}.svg", svg(26, body, style=ostyle))
    body = (f'<rect x="24" y="0" width="{W - 48}" height="12" fill="#f8f8f8"/>'
            f'<path d="M24,0 V12 H{W - 24} V0" stroke="#ccc" fill="none"/>')
    write("out-end.svg", svg(30, body))


def note():
    b = ['<text x="24" y="34" class="v" font-size="17" font-weight="bold">Note</text>',
         '<text x="24" y="66" class="s" font-size="18">I like problems where the right answer is measurable: a latency percentile,</text>',
         '<text x="24" y="90" class="s" font-size="18">a merged pull request, a green verdict. Looking for <tspan font-weight="bold">2027 internships</tspan> in systems,</text>',
         '<text x="24" y="114" class="s" font-size="18">infrastructure and AI agents. Pick a button below to submit.</text>']
    write("note.svg", svg(134, "".join(b)))


BUTTONS = [("Submit by email", "#0a0"), ("Resume (PDF)", BLUE), ("LinkedIn", BLUE), ("Codeforces", BLUE)]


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
         'rendered by scripts/render.py</text>')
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
    nav()
    statement(info.get("maxRating", max(x["newRating"] for x in hist)), len(hist))
    submissions_head()
    for i, row in enumerate(SUBS):
        submission_row(i, row)
    tags()
    example()
    note()
    buttons()
    footer()


if __name__ == "__main__":
    main()
