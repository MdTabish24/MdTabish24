"""Draws the profile README panels as animated SVG. Standard library only.

data.json comes from the portfolio site (public GitHub numbers, refreshed daily).
votes.json holds the Commit Market positions taken through issues (see vote.py).
"""
import json, math, re, urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent
A = json.loads((HERE / "assets.json").read_text(encoding="utf-8"))
IST = timezone(timedelta(hours=5, minutes=30))
INK, INK2, INK3, LINE, LINE2, BG = "#eef1f4", "#b3bac2", "#8b939c", "#22282e", "#4a525b", "#05070a"
used = {}


def width(s, size, f="r"):
    return sum(A["fonts"][f].get(c, A["fonts"][f]["?"])[0] for c in s) * size / 1000


def text(x, y, s, size=16, f="r", fill=INK2, anchor="start"):
    w = width(s, size, f)
    x -= {"start": 0, "middle": w / 2, "end": w}[anchor]
    out, adv = [], 0
    for c in s:
        g = A["fonts"][f].get(c, A["fonts"][f]["?"])
        if g[1]:
            gid = f"{f}{ord(c)}"
            used[gid] = g[1]
            out.append(f'<use href="#{gid}" x="{adv}"/>')
        adv += g[0]
    return f'<g transform="translate({x:.1f} {y:.1f}) scale({size / 1000:g})" fill="{fill}">{"".join(out)}</g>'


def icon(name, x, y, s=24, fill=INK):
    k = s / 24
    if name in A["brand"] or name in A["fill"]:
        d = A["brand"].get(name) or A["fill"][name]
        return f'<path transform="translate({x} {y}) scale({k:g})" d="{d}" fill="{fill}" fill-rule="evenodd"/>'
    return f'<path transform="translate({x} {y}) scale({k:g})" d="{A["line"][name]}" fill="none" stroke="{fill}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>'


DEFS = """<linearGradient id="st" x1="0" x2="1"><stop stop-color="#79828c"/><stop offset="1" stop-color="#c8ced5"/></linearGradient>
<linearGradient id="gl" x1="0" y1="0" x2=".6" y2="1"><stop stop-color="#171c22"/><stop offset=".5" stop-color="#0a0e12"/><stop offset="1" stop-color="#080b0f"/></linearGradient>
<linearGradient id="rim" x1="0" x2="1"><stop stop-color="#8e969f"/><stop offset=".5" stop-color="#e9edf1"/><stop offset="1" stop-color="#565d65"/></linearGradient>
<linearGradient id="bd" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#8b949e"/><stop offset=".3" stop-color="#3a424a"/><stop offset="1" stop-color="#2b3238"/></linearGradient>"""
CSS = "@keyframes fade{from{opacity:0}}@keyframes blink{50%{opacity:0}}@media(prefers-reduced-motion:reduce){*{animation:none!important}}"


def save(name, w, h, body, title, defs="", css="", left=True, right=True, top=None, frame=None):
    """One slice. The frame's side lines run through every slice so that the stack reads as one window."""
    gl = "".join(f'<path id="{k}" d="{d}"/>' for k, d in used.items())
    used.clear()
    if frame is None:
        frame = (f'<path d="M.75 0V{h}" stroke="{LINE2}"/>' if left else "") + (f'<path d="M{w - .75} 0V{h}" stroke="{LINE2}"/>' if right else "")
        frame = f'<rect width="{w}" height="{h}" fill="{BG}"/>' + frame
    if top:
        frame += f'<path d="M{top[0]} .5H{top[1]}" stroke="{LINE}"/>'
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img"><title>{escape(title)}</title><defs>{DEFS}{defs}{gl}</defs><style>{CSS}{css}</style>{frame}{body}</svg>\n'
    (HERE / f"{name}.svg").write_bytes(svg.encode())


def head(icn, title, note, y=40, w=1000, x=34):
    return icon(icn, x, y - 23, 29) + text(x + 45, y, title, 25, "b", INK) + (text(w - 34, y, note, 14, "m", INK2, "end") if note else "")


def glass(x, y, w, h, r=14, stroke="url(#bd)"):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="url(#gl)" stroke="{stroke}"/><path d="M{x + r} {y + .8}H{x + w - r}" stroke="#fff" stroke-opacity=".28"/>'


# ------------------------------------------------------------------ data
def load():
    try:
        with urllib.request.urlopen("https://mdtabish24.github.io/data.json", timeout=30) as r:
            d = json.loads(r.read())
        if len(d["days"]) < 300:
            raise ValueError("short calendar")
        (HERE / "data.json").write_bytes(json.dumps(d, separators=(",", ":")).encode())
    except Exception as e:
        print("using the saved data:", e)
        d = json.loads((HERE / "data.json").read_text())
    return d


D = load()
DAYS = [tuple(x) for x in D["days"]]
FULL = [x for x in DAYS if x[0] <= D["complete_through"]]
VOTES = json.loads((HERE / "votes.json").read_text()) if (HERE / "votes.json").exists() else {}
pd = date.fromisoformat
short = lambda s: f"{pd(s).day} {pd(s):%b}"
i = len(DAYS) - 1
if DAYS[i][1] == 0:
    i -= 1
CUR = 0
while i >= 0 and DAYS[i][1]:
    CUR, i = CUR + 1, i - 1
BEST = run = 0
for _, n in DAYS:
    run = run + 1 if n else 0
    BEST = max(BEST, run)
L90 = FULL[-90:]
ACT = sum(1 for x in L90 if x[1])
CONS = round(ACT / len(L90) * 100)


# ------------------------------------------------------------------ hero
def hero():
    w, h = 1000, 500
    fr = f'<path d="M.75 {h}V22A21 21 0 0122 .75H978A21 21 0 01999.25 22V{h}" fill="{BG}" stroke="{LINE2}" stroke-width="1.5"/>'
    b = '<circle cx="36" cy="28" r="4" fill="#4b535b"/><circle cx="51" cy="28" r="4" fill="#4b535b"/><circle cx="66" cy="28" r="4" fill="#4b535b"/>'
    b += icon("github", 428, 15, 25) + text(465, 34, "@MdTabish24", 17, "r", INK) + text(966, 34, ">_", 18, "m", INK, "end") + f'<path d="M0 55H1000" stroke="{LINE}"/>'
    for x, y in ((70, 120), (440, 215), (90, 290)):
        b += f'<path d="M{x - 24} {y}H{x + 24}M{x} {y - 24}V{y + 24}" stroke="#c8d4e1" stroke-opacity=".13"/>'
    # light: beam, then the photo, dim first and fully lit for a few seconds of every cycle
    b += '<g clip-path="url(#st0)"><g class="beam"><path d="M234 56 L262 56 L440 420 L60 420Z" fill="url(#bm)" filter="url(#bl)"/><ellipse cx="248" cy="56" rx="46" ry="10" fill="#fff" opacity=".5" filter="url(#bl)"/></g>'
    ph = f'x="56" y="108" width="364" height="438" preserveAspectRatio="xMidYMin meet"'
    b += f'<g mask="url(#mk)"><image class="dim" {ph} href="data:image/webp;base64,{A["photo"]["dim"]}"/><image class="lit" {ph} href="data:image/webp;base64,{A["photo"]["lit"]}"/></g>'
    seed = 7
    for k in range(26):
        seed = (seed * 1103515245 + 12345) & 0x7fffffff
        u, v = (seed % 1000) / 1000, (seed // 1000 % 1000) / 1000
        x = 248 + (u - .5) * 150
        b += f'<circle cx="{x:.0f}" cy="0" r="{.6 + v * .9:.1f}" fill="#e8eef6" opacity="0"><animateTransform attributeName="transform" type="translate" values="0 70;{(u - .5) * 120:.0f} 360" dur="{7 + v * 8:.1f}s" begin="-{u * 14:.1f}s" repeatCount="indefinite"/><animate attributeName="opacity" values="0;.7;0" dur="{7 + v * 8:.1f}s" begin="-{u * 14:.1f}s" repeatCount="indefinite"/></circle>'
    b += "</g>"
    x = 470
    b += text(x, 115, "Mohammad", 52, "r", INK) + text(x, 171, "Tabish", 52, "r", INK)
    ax = x + width("Tabish ", 52)
    b += text(ax, 171, "Ansari", 49, "m", "#c9d0d8") + f'<rect class="caret" x="{ax + width("Ansari", 49, "m") + 4:.0f}" y="173" width="27" height="5" fill="{INK}"/>'
    b += text(x, 206, "< Full-Stack Developer | AI Builder |", 16, "m") + text(x, 228, "  Cybersecurity Learner />", 16, "m")
    b += text(x, 264, "Anything that can be imagined, can be programmed.", 18.5, "b", INK)
    b += glass(x, 284, 490, 108)
    lines = ["A developer who builds real systems,", "automates workflows, and explores the", "boundaries of AI & security."]
    b += text(x + 18, 310, "> whoami", 15.5, "m", INK)
    for k, s in enumerate(lines):
        tw = width(s, 15.5, "m") + 4
        b += f'<clipPath id="ty{k}"><rect x="{x + 18}" y="{318 + k * 22}" height="22" width="{tw:.0f}"><animate attributeName="width" values="0;0;{tw:.0f};{tw:.0f}" keyTimes="0;{(.6 + k * 1.2) / 12:.3f};{(1.8 + k * 1.2) / 12:.3f};1" dur="12s" calcMode="linear" repeatCount="indefinite"/></rect></clipPath><g clip-path="url(#ty{k})">{text(x + 18, 334 + k * 22, s, 15.5, "m")}</g>'
    b += f'<rect class="caret" x="{x + 22 + width(lines[2], 15.5, "m"):.0f}" y="365" width="9" height="17" fill="{INK2}"/>'
    pills = [("github", f'{D["contributions"]:,}', "Contributions"), ("flame", f"{BEST} Days", "Best Streak"), ("trophy", str(len(D["achievements"])), "Trophies"), ("starf", "17+", "Projects")]
    for k, (ic, v, l) in enumerate(pills):
        px = 46 + k * 232
        tw = 44 + max(width(v, 21, "b"), width(l, 15.5))
        sx = px + (212 - tw) / 2
        b += glass(px, 412, 212, 64) + icon(ic, sx, 429, 29) + text(sx + 46, 439, v, 21, "b", INK) + text(sx + 46, 461, l, 15.5)
    defs = '<linearGradient id="bm" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#eef3fa" stop-opacity=".62"/><stop offset=".5" stop-color="#dbe4ef" stop-opacity=".17"/><stop offset="1" stop-color="#dbe4ef" stop-opacity="0"/></linearGradient><filter id="bl" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="11"/></filter><linearGradient id="mg" x1="0" y1="0" x2="0" y2="1"><stop offset=".62" stop-color="#fff"/><stop offset=".86" stop-color="#000"/></linearGradient><mask id="mk"><rect x="40" y="56" width="400" height="400" fill="url(#mg)"/></mask><clipPath id="st0"><rect x="2" y="56" width="452" height="354"/></clipPath>'
    css = ".caret{animation:blink 1.1s steps(1) infinite}.lit{animation:lit 12s infinite}.beam{animation:bm 12s infinite}@keyframes lit{0%,34%{opacity:0}35%{opacity:.8}36%{opacity:.1}38%,74%{opacity:1}82%,100%{opacity:0}}@keyframes bm{0%,34%{opacity:.6}35%{opacity:1}36%{opacity:.5}38%,74%{opacity:1}82%,100%{opacity:.6}}@media(prefers-reduced-motion:reduce){.lit{opacity:0}}"
    save("hero", w, h, b, "Mohammad Tabish Ansari. Full-Stack Developer, AI Builder, Cybersecurity Learner.", defs, css, frame=fr)


def skills():
    b = head("code", "Skill Proficiency", "// technologies & experience", 46)
    S = [("java", "Java", 92), ("kotlin", "Kotlin", 88), ("python", "Python", 90), ("react", "PERN (JS)", 95)]
    for k, (ic, n, p) in enumerate(S):
        x, y = 70 + k % 2 * 470, 74 + k // 2 * 46
        b += icon(ic, x, y, 29) + text(x + 46, y + 21, n, 17.5, "r", INK) + f'<rect x="{x + 152}" y="{y + 8}" width="180" height="13" rx="6.5" fill="none" stroke="{LINE2}"/>'
        fw = 176 * p / 100
        b += f'<clipPath id="c{k}"><rect x="{x + 154}" y="{y + 10}" width="{fw:.0f}" height="9" rx="4.5"/></clipPath><g clip-path="url(#c{k})"><rect x="{x + 154}" y="{y + 10}" width="{fw:.0f}" height="9" fill="url(#st)"><animate attributeName="width" from="0" to="{fw:.0f}" dur="1.6s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines=".2 .8 .2 1"/></rect><rect x="{x + 100}" y="{y + 10}" width="46" height="9" fill="#fff" opacity=".45"><animate attributeName="x" values="{x + 100};{x + 350};{x + 350}" keyTimes="0;.35;1" dur="5s" begin="{1.6 + k * .3}s" repeatCount="indefinite"/></rect></g>'
        b += text(x + 398, y + 21, f"{p}%", 17.5, "r", INK, "end")
    save("skills", 1000, 178, b, "Skills, self-rated: Java 92%, Kotlin 88%, Python 90%, PERN 95%", top=(1, 999))


# ------------------------------------------------------------------ chain
def chain(x0, y0, x1, y1, sag, off):
    f = lambda u: (x0 + (x1 - x0) * u, y0 + (y1 - y0) * u + sag * 4 * u * (1 - u))
    pts, L, pr = [(0, f(0))], 0, f(0)
    for k in range(1, 161):
        q = f(k / 160)
        L += math.dist(q, pr)
        pts.append((L, q))
        pr = q
    n = round(L / 14)
    n += 1 - n % 2          # odd, so that the pattern is symmetric and slices meet cleanly
    out, j = "", 0
    for k in range(n):
        d = (k + .5) * L / n
        while j < 159 and pts[j + 1][0] < d:
            j += 1
        a, c = pts[j][1], pts[j + 1][1]
        x, y = (a[0] + c[0]) / 2 - off, (a[1] + c[1]) / 2
        if -20 < x < 270:
            out += f'<use href="#{"lb" if k % 2 else "la"}" transform="translate({x:.1f} {y:.1f}) rotate({math.degrees(math.atan2(c[1] - a[1], c[0] - a[0])):.1f})"/>'
    return out


LINKS = '<linearGradient id="mt" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#f4f7fa"/><stop offset=".35" stop-color="#8a939d"/><stop offset=".6" stop-color="#3a4149"/><stop offset="1" stop-color="#a7b0ba"/></linearGradient><g id="la"><rect x="-10" y="-4.6" width="20" height="9.2" rx="4.6" fill="none" stroke="#000" stroke-opacity=".6" stroke-width="4"/><rect x="-10" y="-4.6" width="20" height="9.2" rx="4.6" fill="none" stroke="url(#mt)" stroke-width="2.4"/></g><g id="lb"><path d="M-7.500 0H7.500" stroke="#59616a" stroke-width="3.6" stroke-linecap="round"/><path d="M-6.500 -.9H6.500" stroke="#eef2f6" stroke-width="1" stroke-linecap="round"/></g>'.replace(".500", ".5")
TOP = [("checkout", "java", "Java", ["Course Checkout", "& Receipts"], ["One-page checkout that", "stores registrations and", "emails a UPI QR with a", "PDF receipt."], "Spring Boot · PostgreSQL"),
       ("whatsapp", "python", "Python", ["AI WhatsApp", "Automation"], ["Answers leads in Hinglish", "over the WhatsApp Cloud", "API and syncs them to", "Google Sheets."], "Flask · OpenAI · Webhooks"),
       ("youlearn", "kotlin", "Kotlin", ["YouLearn, Offline", "AI Study App"], ["Six AI models on the", "phone: chat, document", "Q&A, OCR and voice with", "no internet."], "Android · On-device LLMs"),
       ("chatorbit", "react", "PERN", ["Chat Orbitor,", "Unified Inbox"], ["Seven messaging apps in", "one real-time inbox, with", "encrypted tokens and a", "job queue."], "React · Node · PostgreSQL")]


def projects():
    save("projects", 1000, 66, head("layers", "Featured Projects", "// core builds across different stacks", 46), "Featured projects", top=(1, 999))
    for k, (v, ic, tag, name, desc, stack) in enumerate(TOP):
        off, y = k * 250, 26
        b = "".join(chain(125 + j * 250, y, 375 + j * 250, y, 14 if 0 <= j < 3 else 9, off) for j in (k - 1, k))
        sway = [".0;1.1;-.8;.5;-.3;0", ".0;-1;.9;-.5;.3;0"][k % 2]
        rot = ";".join(f"{float(a)} 125 {y}" for a in sway.split(";"))
        g = "".join(f'<use href="#{"lb" if j % 2 else "la"}" transform="translate(125 {y + 12 + j * 12}) rotate(90)"/>' for j in range(3))
        tw = 66 + width(tag, 19)
        g += f'<rect x="{125 - tw / 2:.0f}" y="66" width="{tw:.0f}" height="38" rx="12" fill="url(#gl)" stroke="url(#bd)"/>' + icon(ic, round(125 - tw / 2 + 18), 74, 22) + text(125 - tw / 2 + 50, 91, tag, 19, "r", INK)
        g += glass(15, 112, 220, 318, 15)
        for j, s in enumerate(name):
            g += text(32, 144 + j * 23, s, 18.5, "b", INK)
        g += icon("open", 200, 129, 18)
        for j, s in enumerate(desc):
            g += text(32, 197 + j * 21, s, 15.5)
        g += text(32, 282, stack, 12, "m", INK3)
        g += f'<clipPath id="v"><rect x="30" y="298" width="190" height="107" rx="11"/></clipPath><g clip-path="url(#v)"><rect x="30" y="298" width="190" height="107" fill="#0a0d11"/>'
        for j, fr in enumerate(A["frames"][v]):
            g += f'<image class="f" style="animation-delay:{j * 1.6 - 9.6:.1f}s" x="30" y="298" width="190" height="107" preserveAspectRatio="xMidYMid slice" href="data:image/jpeg;base64,{fr}"/>'
        g += f'<rect x="30" y="402" height="3" width="0" fill="#fff" opacity=".8"><animate attributeName="width" values="0;190" dur="9.6s" repeatCount="indefinite"/></rect></g><rect x="30" y="298" width="190" height="107" rx="11" fill="none" stroke="{LINE2}"/>'
        g += '<circle cx="125" cy="351" r="19" fill="#05070a" fill-opacity=".5" stroke="#fff" stroke-width="1.5"/><path d="M119 342l15 9-15 9z" fill="#fff"/>'
        b += f'<g>{g}<animateTransform attributeName="transform" type="rotate" values="{rot}" keyTimes="0;.2;.4;.6;.8;1" calcMode="spline" keySplines=".4 0 .6 1;.4 0 .6 1;.4 0 .6 1;.4 0 .6 1;.4 0 .6 1" dur="{6.5 + k * .6:.1f}s" repeatCount="indefinite"/></g>'
        b += f'<circle cx="125" cy="{y}" r="8.5" fill="none" stroke="url(#rim)" stroke-width="3.2"/>'
        save(f"p{k + 1}", 250, 448, b, f"{tag}: {' '.join(name)}. {' '.join(desc)}", LINKS, ".f{opacity:0;animation:fr 9.6s infinite}@keyframes fr{0%,15.5%{opacity:1}17.5%,97%{opacity:0}100%{opacity:1}}@media(prefers-reduced-motion:reduce){.f:first-of-type{opacity:1}}", k == 0, k == 3)


# ------------------------------------------------------------------ stats
def flip(x, y, ch, delay, w=41, h=76):
    prev = str((int(ch) + 9) % 10)
    half = lambda c, dy: text(x + w / 2, y + 54, c, 47, "r", "#eef1f3", "middle")
    cid = f"{x}".replace(".", "_")
    d = f'<clipPath id="t{cid}"><rect x="{x}" y="{y}" width="{w}" height="{h / 2}"/></clipPath><clipPath id="b{cid}"><rect x="{x}" y="{y + h / 2}" width="{w}" height="{h / 2}"/></clipPath>'
    top = lambda c: f'<g clip-path="url(#t{cid})"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="url(#f1)"/>{half(c, 0)}</g>'
    bot = lambda c: f'<g clip-path="url(#b{cid})"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="url(#f2)"/>{half(c, 0)}</g>'
    o = f"transform-origin:{x + w / 2}px {y + h / 2}px;animation-delay:{delay:.2f}s"
    return d + f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="#14181c"/>{top(ch)}{bot(ch)}<g class="pb" style="{o}">{bot(prev)}</g><g class="ft" style="{o}">{top(prev)}</g><g class="fb" style="{o}">{bot(ch)}</g><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="none" stroke="#fff" stroke-opacity=".22"/><path d="M{x} {y + h / 2}h{w}" stroke="#020304" stroke-width="2.5"/><path d="M{x} {y + h / 2 + 1.6}h{w}" stroke="#fff" stroke-opacity=".1"/>'


def stats():
    w, h = 1000, 268
    b = f'<rect x="14" y="12" width="972" height="244" rx="17" fill="#06090c" stroke="url(#bd)"/><path d="M34 12.8H966" stroke="#fff" stroke-opacity=".4"/><path d="M34 255H966" stroke="#fff" stroke-opacity=".18"/>'
    b += icon("github", 40, 30, 34) + f'<path d="M91 34v26" stroke="{INK3}"/>' + text(108, 56, "GitHub Stats & Activity", 26, "b", INK) + text(960, 54, "// development consistency", 13.5, "m", INK2, "end") + f'<path d="M38 78H962" stroke="{LINE}"/>'
    items = [("commits", "Commits", "branch"), ("stars", "Stars", "star"), ("repos", "Repos", "layers"), ("prs", "PRs", "pr")]
    strs = [str(D[k]).zfill(2) for k, *_ in items]
    dw = 35
    tot = sum(len(s) * (dw + 2) for s in strs)
    gap = (478 - 44 - tot) / 3
    x = 44
    for (k, l, ic), s in zip(items, strs):
        x0 = x
        for hx in (x0 - 6, x0 + len(s) * (dw + 2)):
            b += f'<rect x="{hx:.1f}" y="128" width="4" height="17" rx="2" fill="url(#hg)"/>'
        for c in s:
            b += flip(round(x, 1), 99, c, (x / 500) * 1.2, dw)
            x += dw + 2
        cx = (x0 + x - 2) / 2
        lw = 27 + width(l, 16.5)
        b += icon(ic, round(cx - lw / 2, 1), 190, 20) + text(cx - lw / 2 + 27, 206, l, 16.5, "r", "#dfe3e7")
        x += gap
    R, C = 78, 2 * math.pi * 78
    spy = '<path d="M34 276 L120 322 168 350 4 350Z" fill="url(#coat)"/><path d="M34 276 L120 322 168 350M406 276 L320 322 272 350" fill="none" stroke="url(#rim)" stroke-width="1.4"/><path d="M406 276 L320 322 272 350 436 350Z" fill="url(#coat)"/><path d="M104 118 C112 70 120 34 146 20 C174 6 196 18 220 24 C244 18 266 6 294 20 C320 34 328 70 336 118Z" fill="url(#hat)" stroke="#6d757e"/><path d="M106 84 C160 102 280 102 334 84 L339 120 C280 138 160 138 101 120Z" fill="url(#band)"/><path d="M6 116 C30 92 74 98 103 112 C160 134 280 134 337 112 C366 98 410 92 434 116 C438 138 396 150 356 150 C300 152 268 172 220 172 C172 172 140 152 84 150 C44 150 2 138 6 116Z" fill="url(#hat)" stroke="#8b939c"/><path d="M6 116 C30 92 74 98 103 112 C160 134 280 134 337 112 C366 98 410 92 434 116" fill="none" stroke="url(#rim)" stroke-width="1.6"/>'
    for cx, v, unit, sub, fr, ic in ((125, str(CUR), "DAY STREAK", f"best {BEST}", CUR / max(BEST, 1), "flame"), (315, f"{CONS}%", "CONSISTENCY", "last 90 days", CONS / 100, "aim")):
        a = C * max(.012, min(1, fr))
        spy += f'<circle cx="{cx}" cy="232" r="{R}" fill="#070a0d" stroke="#4b525a" stroke-width="9"/><circle cx="{cx}" cy="232" r="{R}" fill="none" stroke="#d9dfe5" stroke-width="9" stroke-dasharray="{a:.1f} {C:.1f}" transform="rotate(-90 {cx} 232)"><animate attributeName="stroke-dasharray" from="0 {C:.1f}" to="{a:.1f} {C:.1f}" dur="1.8s" fill="freeze"/></circle>'
        spy += f'<g><animateTransform attributeName="transform" type="translate" values="0 0;-6 2;-6 2;6 2;6 2;0 0" keyTimes="0;.1;.4;.5;.85;1" dur="7s" repeatCount="indefinite"/>{icon(ic, cx - 17, 168, 34, "#fff")}{text(cx, 245, v, 43, "b", "#fff", "middle")}{text(cx, 271, unit, 17, "b", "#dfe3e7", "middle")}{text(cx, 293, sub, 15.5, "r", "#b3bac2", "middle")}</g>'
    spy += '<path d="M202 226 C208 206 232 206 238 226 L238 238 C230 222 210 222 202 238Z" fill="url(#rim)"/>'
    b += f'<g transform="translate(492 59) scale(.56)">{spy}</g>'
    b += glass(738, 94, 226, 146)
    b += icon("trophy", 756, 108, 27) + text(795, 129, "GitHub Trophies", 18.5, "b", INK) + f'<path d="M752 146H950" stroke="{LINE}"/>'
    ti = {"Pair Extraordinaire": "code", "Pull Shark": "pr", "Quickdraw": "flame", "YOLO": "starf"}
    n = min(4, len(D["achievements"]))
    for k, a in enumerate(D["achievements"][:4]):
        tx = 754 + k * 50
        b += f'<g transform="translate({tx} 164) scale(.74)"><path d="M16 14H6c0 12 4 18 13 19M48 14h10c0 12-4 18-13 19" fill="none" stroke="url(#cup)" stroke-width="3.5"/><path d="M14 8h36c0 20-4 32-14 35v6h8v4H20v-4h8v-6C18 40 14 28 14 8Z" fill="url(#cup)"/><rect x="17" y="54" width="30" height="5" rx="1.5" fill="#c9d0d7"/>{icon(ti.get(a, "starf"), 22, 14, 20, "#14181c")}</g>'
    b += f'<g clip-path="url(#tp)"><rect x="700" y="94" width="26" height="146" fill="#fff" opacity=".1" transform="skewX(-18)"><animate attributeName="x" values="740;1060;1060" keyTimes="0;.3;1" dur="6s" repeatCount="indefinite"/></rect></g>'
    defs = '<clipPath id="tp"><rect x="738" y="94" width="226" height="146" rx="14"/></clipPath><linearGradient id="f1" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#252b30"/><stop offset=".5" stop-color="#15191d"/></linearGradient><linearGradient id="f2" x1="0" y1="0" x2="0" y2="1"><stop offset=".5" stop-color="#0f1216"/><stop offset="1" stop-color="#1d2227"/></linearGradient><linearGradient id="hg" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#9aa3ac"/><stop offset=".45" stop-color="#2b3036"/><stop offset="1" stop-color="#8d959e"/></linearGradient><linearGradient id="hat" x1="0" y1="0" x2="1" y2=".3"><stop stop-color="#3a4046"/><stop offset=".22" stop-color="#14171b"/><stop offset=".5" stop-color="#22272c"/><stop offset=".8" stop-color="#0b0d10"/><stop offset="1" stop-color="#33393f"/></linearGradient><linearGradient id="band" x1="0" x2="1"><stop stop-color="#1b1e22"/><stop offset=".3" stop-color="#8a929b"/><stop offset=".55" stop-color="#41474e"/><stop offset=".75" stop-color="#a3abb4"/><stop offset="1" stop-color="#1b1e22"/></linearGradient><linearGradient id="coat" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#23282d"/><stop offset="1" stop-color="#07090b"/></linearGradient><linearGradient id="cup" x1="0" x2="1" y2=".3"><stop stop-color="#f7f9fb"/><stop offset=".45" stop-color="#aab2bb"/><stop offset=".6" stop-color="#e6eaee"/><stop offset="1" stop-color="#747c85"/></linearGradient>'
    css = ".ft,.fb{transform:scaleY(0);animation:ft 9s ease-in infinite}.fb{animation:fb 9s ease-out infinite}.pb{opacity:0;animation:pb 9s infinite}@keyframes ft{0%{transform:scaleY(1)}2.4%,100%{transform:scaleY(0)}}@keyframes fb{0%,2.4%{transform:scaleY(0)}5%{transform:scaleY(1)}5.1%,100%{transform:scaleY(0)}}@keyframes pb{0%,4.9%{opacity:1}5%,100%{opacity:0}}"
    save("stats", w, h, b, f'GitHub stats: {D["commits"]} commits, {D["stars"]} stars, {D["repos"]} repositories, {D["prs"]} pull requests (public). Streak {CUR} days, best {BEST}. Consistency {CONS}%. Trophies: {", ".join(D["achievements"])}', defs, css, top=(1, 999))


# ------------------------------------------------------------------ market
def settle():
    m, score = dict(FULL), {}
    for day, bets in VOTES.items():
        prev = (pd(day) - timedelta(1)).isoformat()
        if day in m and prev in m and m[day] != m[prev]:
            up = m[day] > m[prev]
            for user, side in bets.items():
                s = score.setdefault(user, [0, 0])
                s[0 if (side == "buy") == up else 1] += 1
    return sorted(score.items(), key=lambda q: (-q[1][0], q[1][1], q[0]))


def market():
    tomorrow = (datetime.now(IST).date() + timedelta(1)).isoformat()
    same = [n for d, n in FULL if pd(d).weekday() == pd(tomorrow).weekday()][-8:]
    e = FULL[-21][1]
    for _, n in FULL[-21:]:
        e += (n - e) * .25
    fc, last = max(0, round(.45 * sum(same) / len(same) + .55 * e)), FULL[-1]
    dl = fc - last[1]
    ar = "↑" if dl > 0 else "↓" if dl < 0 else "→"
    w, h, l, r, t, bt = 1000, 372, 82, 74, 112, 40
    b = head("bars", "Commit Market", "", 46) + text(84 + width("Commit Market", 25, "b") + 12, 45, "Predict next day's commit activity", 15.5) + text(966, 45, "last 30 days", 14, "m", INK2, "end")
    s0 = len(FULL) - 30
    cs = []
    for j in range(s0, len(FULL)):
        o, c = FULL[j - 1][1], FULL[j][1]
        tri = [FULL[j - 2][1], o, c]
        cs.append((FULL[j][0], o, c, max(tri), min(tri)))
    top = max([fc, 4] + [c[3] for c in cs])
    step = next((s for s in (1, 2, 5, 10, 20, 25, 50) if top / s <= 5), 100)
    mx = math.ceil(top / step) * step
    cw = (w - l - r) / 31
    X, Y = (lambda k: l + (k + .5) * cw), (lambda v: h - bt - v / mx * (h - t - bt))
    for v in range(0, mx + 1, step):
        b += f'<path d="M{l} {Y(v):.1f}H{w - r + 24}" stroke="#171c21"/>' + text(l - 14, Y(v) + 5, str(v), 14, "r", INK2, "end")
    for k in range(0, 30, 4):
        b += f'<path d="M{X(k):.1f} {t}V{h - bt}" stroke="#0f1317"/>' + text(X(k), h - 14, short(cs[k][0]), 14, "r", INK2, "middle")
    pts = []
    for k in range(30):
        a = [c[2] for c in cs[max(0, k - 4):k + 1]]
        pts.append(f"{X(k):.1f} {Y(sum(a) / len(a)):.1f}")
    g = f'<path d="M{"L".join(pts)}" fill="none" stroke="#c8d4e1" stroke-opacity=".32" stroke-width="1.5"/>'
    for k, (d, o, c, hi, lo) in enumerate(cs):
        up = c >= o
        g += f'<path d="M{X(k):.1f} {Y(hi):.1f}V{Y(lo):.1f}" stroke="#98a1ab" stroke-width="1.2"/><rect x="{X(k) - 7:.1f}" y="{Y(max(o, c)):.1f}" width="14" height="{max(2.5, abs(Y(o) - Y(c))):.1f}" rx="2" fill="{"#dde2e7" if up else "#12171c"}" stroke="{"#dde2e7" if up else "#8a939d"}"><title>{short(d)}: {c}</title></rect>'
    b += f'<clipPath id="pl"><rect x="0" y="60" width="{w}" height="{h}"><animate attributeName="width" values="0;{w};{w}" keyTimes="0;.9;1" dur="2.6s" fill="freeze"/></rect></clipPath><g clip-path="url(#pl)">{g}</g>'
    fx, fy = X(30), Y(fc)
    b += f'<path d="M{X(29):.1f} {Y(last[1]):.1f}L{fx:.1f} {fy:.1f}" stroke="#e8ecf0" stroke-width="1.5" stroke-dasharray="4 4"><animate attributeName="stroke-dashoffset" values="16;0" dur="1.2s" repeatCount="indefinite"/></path><path d="M{fx:.1f} {fy - 10:.1f}V112" stroke="#e6f0ff" stroke-opacity=".28"/><circle cx="{fx:.1f}" cy="{fy:.1f}" r="8" fill="#e6f0ff" opacity=".2"><animate attributeName="r" values="7;15;7" dur="2.4s" repeatCount="indefinite"/></circle><circle cx="{fx:.1f}" cy="{fy:.1f}" r="5" fill="#fff" stroke="{BG}" stroke-width="2"/>'
    b += glass(752, 62, 214, 50, 10) + text(768, 83, f"Predicted ({short(tomorrow)})", 14) + text(768, 103, f"{ar} {fc} contributions ({dl:+d})", 14.5, "b", INK)
    save("market", w, h, b, f"Contributions per day, last 30 days. Forecast for {short(tomorrow)}: {fc}. White candles are up days, hollow candles are down days.", top=(1, 999))
    bets = VOTES.get(tomorrow, {})
    nb = sum(1 for v in bets.values() if v == "buy")
    for name, lab, arrow, x in (("buy", "BUY", "↑", 34), ("sell", "SELL", "↓", 10)):
        bb = f'<g><rect x="{x}" y="14" width="206" height="54" rx="13" fill="url(#bt)" stroke="#dfe5ec"/><path d="M{x + 13} 14.800H{x + 193}" stroke="#fff" stroke-opacity=".6"/>'.replace(".800", ".8") + text(x + 103, 48, f"{lab} {arrow}", 21, "b", INK, "middle") + f'<rect x="{x}" y="14" width="206" height="54" rx="13" fill="none" stroke="#fff" opacity="0"><animate attributeName="opacity" values="0;.9;0" dur="3s" begin="{0 if name == "buy" else 1.5}s" repeatCount="indefinite"/></rect></g>'
        save(name, 250, 112, bb + text(x + 103, 92, f"{'up' if name == 'buy' else 'down'} on {short(tomorrow)}", 13.5, "r", INK2, "middle"), f"{lab}: predict the graph goes {'up' if name == 'buy' else 'down'} tomorrow", '<linearGradient id="bt" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#2c333a"/><stop offset="1" stop-color="#0a0d11"/></linearGradient>', left=name == "buy", right=False)
    board = settle()[:3]
    f = icon("aim", 24, 20, 28) + text(66, 32, f"Crowd for {short(tomorrow)}: {nb} buy, {len(bets) - nb} sell", 16.5, "b", INK)
    f += text(66, 56, ("Top: " + ", ".join(f"@{u[:14]} {s[0]}-{s[1]}" for u, s in board)) if board else "No settled calls yet. Make the first one.", 14.5)
    f += text(66, 79, "Calls close at midnight IST and settle a day later.", 13.5, "r", INK3) + text(66, 99, "Body: day to day. Wick: 3-day range.", 13.5, "r", INK3)
    save("crowd", 500, 112, f, f"Crowd: {nb} buy, {len(bets) - nb} sell", left=False)


# ------------------------------------------------------------------ heat + orbit + links
def heat():
    b = head("cal", "Contribution Graph", "", 44, 500)
    c, g = 6.6, 1.7
    pre = (pd(DAYS[0][0]).weekday() + 1) % 7
    col = ["#12171c", "#303840", "#57616b", "#8d97a2", "#dfe4e9"]
    pm, px = "", -99
    for k, (d, n) in enumerate(DAYS):
        q = k + pre
        x, y = 34 + q // 7 * (c + g), 92 + q % 7 * 15.6
        lv = 0 if not n else 1 if n < 4 else 2 if n < 12 else 3 if n < 30 else 4
        an = f'<animate attributeName="opacity" values="1;.45;1" dur="{2.4 + k % 5 * .5}s" begin="{k % 7 * .3:.1f}s" repeatCount="indefinite"/>' if lv == 4 else ""
        b += f'<rect x="{x:.1f}" y="{y:.1f}" width="{c}" height="13.6" rx="2" fill="{col[lv]}">{an}</rect>'
        if d[5:7] != pm and q % 7 == 0:
            if x - px > 38:
                b += text(x, 82, f"{pd(d):%b}", 12, "m", INK3)
                px = x
            pm = d[5:7]
    tot, cnt = [0] * 7, [0] * 7
    for d, n in FULL:
        tot[pd(d).weekday()] += n
        cnt[pd(d).weekday()] += 1
    av = [a / k for a, k in zip(tot, cnt)]
    b += text(34, 240, "Average by weekday", 15.5)
    for k, n in enumerate("Mon Tue Wed Thu Fri Sat Sun".split()):
        x, hh = 34 + k * 63, max(3, av[k] / max(av) * 82)
        b += text(x + 22, 350 - hh, f"{av[k]:.1f}", 13.5, "r", INK2, "middle") + f'<path d="M{x + 10} 358V{358 - hh + 4:.1f}q0-4 4-4h16q4 0 4 4V358Z" fill="#aeb6bf"/>' + text(x + 22, 378, n, 14, "r", INK2, "middle")
    save("heat", 500, 400, b, f'{D["contributions"]:,} contributions in the last 12 months', right=False, top=(1, 500))


CONTACT = [("gmail", "Mail"), ("whatsapp", "WhatsApp"), ("instagram", "Instagram"), ("linkedin", "LinkedIn"), ("x", "X"), ("facebook", "Facebook"), ("github", "GitHub")]


def orbit():
    b = head("send", "Get In Touch", "", 44, 500) + f'<path d="M.5 0V400" stroke="{LINE}"/>'
    cx, cy = 250, 226
    rings = ((190, 132), (124, 88))
    for a, c in rings:
        b += f'<ellipse cx="{cx}" cy="{cy}" rx="{a}" ry="{c}" fill="none" stroke="#d2dcec" stroke-opacity=".3" stroke-dasharray="4 5"/>'
    b += f'<circle cx="{cx}" cy="{cy}" r="74" fill="#dfe8f5" opacity=".07" filter="url(#gw)"/><circle cx="{cx}" cy="{cy}" r="50" fill="none" stroke="#e1ebf8"><animate attributeName="r" values="48;78" dur="2.6s" repeatCount="indefinite"/><animate attributeName="opacity" values=".7;0" dur="2.6s" repeatCount="indefinite"/></circle><circle cx="{cx}" cy="{cy}" r="48" fill="url(#core)" stroke="#dfe5ec"/>' + icon("github", cx - 25, cy - 25, 50)
    for k, (ic, n) in enumerate(CONTACT):
        outer = k < 4
        a, c = rings[0 if outer else 1]
        path = f"M{cx - a} {cy}a{a} {c} 0 1 {1 if outer else 0} {2 * a} 0a{a} {c} 0 1 {1 if outer else 0} {-2 * a} 0"
        dur = 30 if outer else 22
        beg = dur * (k / 4 if outer else (k - 4) / 3)
        b += f'<g><circle r="23" fill="url(#pn)" stroke="#cdd5de"/>{icon(ic, -11, -11, 22)}<animateMotion dur="{dur}s" begin="-{beg:.2f}s" repeatCount="indefinite" path="{path}"/></g>'
    save("orbit", 500, 400, b, "Get in touch: mail, WhatsApp, Instagram, LinkedIn, X, Facebook, GitHub. Use the buttons below.", '<filter id="gw" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="16"/></filter><radialGradient id="core" cy=".3"><stop stop-color="#2c343d"/><stop offset="1" stop-color="#0a0d11"/></radialGradient><radialGradient id="pn" cx=".35" cy=".28" r=".8"><stop stop-color="#39424c"/><stop offset="1" stop-color="#0a0e12"/></radialGradient>', left=False, top=(0, 499))


def links():
    L = CONTACT + [("send", "Resume")]
    for k, (ic, n) in enumerate(L):
        b = f'<rect x="{12 if k else 18}" y="14" width="{101 if 0 < k < 7 else 95}" height="66" rx="13" fill="url(#gl)" stroke="url(#bd)"/>' + icon(ic, 51.5 + (3 if k == 0 else -3 if k == 7 else 0), 23, 25) + text(63 + (3 if k == 0 else -3 if k == 7 else 0), 70, n, 14.5, "r", INK, "middle")
        save(f"c{k + 1}", 125, 92, b, n, left=k == 0, right=k == 7, top=(0, 125))
    w, h = 1000, 58
    fr = f'<path d="M.75 0V36A21 21 0 0022 57.25H978A21 21 0 00999.25 36V0" fill="{BG}" stroke="{LINE2}" stroke-width="1.5"/>'
    q = "“Code · Automate · Secure · Build”"
    b = text(34, 36, "> " + q, 15.5, "m") + f'<rect x="{40 + width("> " + q, 15.5, "m"):.0f}" y="23" width="9" height="17" fill="{INK2}" style="animation:blink 1.1s steps(1) infinite"/>' + text(966, 36, "mdtabish24.github.io", 14.5, "m", INK, "end")
    save("footer", w, h, b, "Code, Automate, Secure, Build. Open the full interactive site: mdtabish24.github.io", top=(1, 999), frame=fr)


for fn in (hero, skills, projects, stats, market, heat, orbit, links):
    fn()
print("built", sum(p.stat().st_size for p in HERE.glob("*.svg")) // 1024, "KB;", "streak", CUR, BEST, "consistency", CONS)
